"""Top-level driver for the WDM multi-channel experiment (Phase 1).

Runs the C = 8 channel frame through ``wdm_encrypt`` at the main precision
(p = 16, full sanity metrics per channel) and at the control precision
(p = 8, reversibility + ciphertext hash only), then writes a
machine-checkable ``results_summary.md`` next to this script, following the
recording convention of the parent demo's ``run_demo.py`` (PARAMS + env
versions + per-result SHA256 + one results hash).

Determinism gate: the summary contains no wall-clock fields, so two
consecutive runs must produce byte-identical ``results_summary.md`` files;
the printed results hash is the comparison handle.

Gates: every channel must round-trip with zero bit errors at both p = 16
and p = 8; otherwise the script exits non-zero before writing the summary.
"""

from __future__ import annotations

import hashlib
import json
import platform
import sys
from pathlib import Path

import numpy as np
from PIL import Image

WDM_DIR = Path(__file__).resolve().parent
DEMO_DIR = WDM_DIR.parent
for _d in (str(WDM_DIR), str(DEMO_DIR)):
    if _d not in sys.path:
        sys.path.insert(0, _d)

import encrypt as enc  # noqa: E402
import metrics  # noqa: E402
import wdm_config  # noqa: E402
import wdm_encrypt  # noqa: E402
from chaos_map import default_prime  # noqa: E402

PARAMS = wdm_config.PARAMS


def load_payloads() -> tuple[list[np.ndarray], dict[str, str]]:
    """Load the 8 channel payloads; return (arrays in channel order, hashes).

    Lookup order per image: ``wdm/images/`` first, then the parent demo's
    ``images/``; every file must be a 256x256 8-bit grayscale PNG.
    """
    plains, hashes = [], {}
    for name in PARAMS["images"]:
        for base in (WDM_DIR / "images", DEMO_DIR / "images"):
            path = base / f"{name}_256.png"
            if path.exists():
                break
        else:
            raise FileNotFoundError(f"payload image not found: {name}")
        arr = np.asarray(Image.open(path), dtype=np.uint8)
        assert arr.shape == (256, 256), f"{name}: unexpected shape {arr.shape}"
        plains.append(arr)
        hashes[name] = hashlib.sha256(path.read_bytes()).hexdigest()
    return plains, hashes


def run_main(plains: list[np.ndarray]) -> list[dict]:
    """p = p_main: full per-channel metrics; aborts on any bit error."""
    p = PARAMS["p_main"]
    rng = np.random.default_rng(PARAMS["global_seed"])
    records = []
    for c, plain in enumerate(plains):
        errors, res = wdm_encrypt.roundtrip_channel(plain, c, p)
        cipher = res.cipher
        npcrs, uacis = [], []
        for _ in range(PARAMS["npcr_flips"]):
            mod = plain.copy()
            fr = int(rng.integers(0, plain.shape[0]))
            fc = int(rng.integers(0, plain.shape[1]))
            mod[fr, fc] ^= 1
            # artifacts depend only on (sub-key, shape); reuse res.artifacts.
            cipher2 = enc.encrypt(mod, res.artifacts)
            npcrs.append(metrics.npcr(cipher, cipher2))
            uacis.append(metrics.uaci(cipher, cipher2))
        rec = {
            "channel": c,
            "frequency_thz": round(res.frequency_thz, 2),
            "image": PARAMS["images"][c],
            "sub_key_hex": res.sub_key.hex(),
            "bit_errors": errors,
            "reversible": errors == 0,
            "entropy_plain": metrics.entropy(plain),
            "entropy_cipher": metrics.entropy(cipher),
            "chi2_cipher": metrics.histogram_chi2(cipher),
            "npcr": float(np.mean(npcrs)),
            "uaci": float(np.mean(uacis)),
            "sbox_tries_min": int(np.min(res.artifacts.sbox_tries)),
            "sbox_tries_max": int(np.max(res.artifacts.sbox_tries)),
            "sbox_tries_mean": float(np.mean(res.artifacts.sbox_tries)),
            "prng8_guard_events": res.artifacts.guard_events,
            "weak_key_events": res.artifacts.weak_key_events,
            "cipher_sha256": hashlib.sha256(cipher.tobytes()).hexdigest(),
        }
        records.append(rec)
        print(f"[p={p} ch{c} {rec['image']}] reversible={rec['reversible']} "
              f"entropy={rec['entropy_cipher']:.4f} NPCR={rec['npcr']:.4f}% "
              f"UACI={rec['uaci']:.4f}%")
    return records


def run_control(plains: list[np.ndarray]) -> list[dict]:
    """p = p_control: reversibility + ciphertext hash only."""
    p = PARAMS["p_control"]
    records = []
    for c, plain in enumerate(plains):
        errors, res = wdm_encrypt.roundtrip_channel(plain, c, p)
        rec = {
            "channel": c,
            "image": PARAMS["images"][c],
            "bit_errors": errors,
            "reversible": errors == 0,
            "cipher_sha256": hashlib.sha256(res.cipher.tobytes()).hexdigest(),
        }
        records.append(rec)
        print(f"[p={p} ch{c} {rec['image']}] reversible={rec['reversible']}")
    return records


def write_summary(records16: list[dict], records8: list[dict],
                  image_hashes: dict[str, str]) -> tuple[Path, str]:
    env = {
        "python": platform.python_version(),
        "numpy": np.__version__,
        "PIL": Image.__version__,
        "platform": platform.platform(),
    }
    params = dict(PARAMS)
    params["q_main"] = default_prime(PARAMS["p_main"])
    params["q_control"] = default_prime(PARAMS["p_control"])
    digest_src = json.dumps({"params": params, "p16": records16,
                             "p8": records8}, sort_keys=True).encode()
    results_hash = hashlib.sha256(digest_src).hexdigest()

    lines = []
    lines.append("# WDM results_summary.md — 多信道（C=8）实验结果汇总\n")
    lines.append("> Phase 1 门禁：p=16 与 p=8 下 8 信道加解密往返全部零误码；")
    lines.append("> 本文件不含任何时钟字段，连续两次运行应逐比特一致"
                 "（以结果哈希验证）。\n")
    lines.append("## 环境版本 Environment\n")
    for k, v in env.items():
        lines.append(f"- {k}: `{v}`")
    lines.append("\n## 参数 Parameters（wdm_config.PARAMS）\n")
    lines.append("```json")
    lines.append(json.dumps(params, indent=2))
    lines.append("```")
    lines.append("\n## 信道规划（ITU 频率表）与子密钥\n")
    lines.append("| ch | f (THz) | 载荷图 | K_c (SHA-256(K‖c)[0:16]) |")
    lines.append("|---|---|---|---|")
    for r in records16:
        lines.append(f"| {r['channel']} | {r['frequency_thz']:.2f} "
                     f"| {r['image']} | `{r['sub_key_hex']}` |")
    lines.append("\n## 载荷图像 SHA256\n")
    for name, sha in image_hashes.items():
        lines.append(f"- {name}_256.png: `{sha}`")
    lines.append("（来源：新图见 `SOURCES.md`，既有 3 张见 `../images/SOURCES.md`）")
    lines.append(f"\n## 主配置 p={PARAMS['p_main']} 每信道指标\n")
    lines.append("| ch | image | entropy plain | entropy cipher | χ² cipher "
                 "| NPCR% | UACI% | S-Box tries min/mean/max | reversible |")
    lines.append("|---|---|---|---|---|---|---|---|---|")
    for r in records16:
        lines.append(
            f"| {r['channel']} | {r['image']} | {r['entropy_plain']:.4f} | "
            f"{r['entropy_cipher']:.4f} | {r['chi2_cipher']:.1f} | "
            f"{r['npcr']:.4f} | {r['uaci']:.4f} | "
            f"{r['sbox_tries_min']}/{r['sbox_tries_mean']:.2f}/"
            f"{r['sbox_tries_max']} | "
            f"{'YES' if r['reversible'] else 'NO'} |")
    lines.append("\n### 诊断与密文哈希（p=16）\n")
    lines.append("| ch | bit errors | PRNG8 guard | weak-key events "
                 "| cipher SHA256 |")
    lines.append("|---|---|---|---|---|")
    for r in records16:
        lines.append(f"| {r['channel']} | {r['bit_errors']} | "
                     f"{r['prng8_guard_events']} | {r['weak_key_events']} | "
                     f"`{r['cipher_sha256'][:16]}…` |")
    lines.append(f"\n## 对照 p={PARAMS['p_control']} 可逆性\n")
    lines.append("| ch | image | bit errors | reversible | cipher SHA256 |")
    lines.append("|---|---|---|---|---|")
    for r in records8:
        lines.append(f"| {r['channel']} | {r['image']} | {r['bit_errors']} | "
                     f"{'YES' if r['reversible'] else 'NO'} | "
                     f"`{r['cipher_sha256'][:16]}…` |")
    lines.append(f"\n## 结果哈希\n\n- results hash (params+records, SHA256): "
                 f"`{results_hash}`\n")
    path = WDM_DIR / "results_summary.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path, results_hash


def main() -> None:
    plains, image_hashes = load_payloads()
    records16 = run_main(plains)
    records8 = run_control(plains)
    if not all(r["reversible"] for r in records16 + records8):
        raise SystemExit("FATAL: round-trip bit errors detected; "
                         "summary not written")
    path, results_hash = write_summary(records16, records8, image_hashes)
    print(f"summary -> {path}")
    print(f"results hash: {results_hash}")


if __name__ == "__main__":
    sys.exit(main())
