"""Top-level driver for the reproducible image-encryption demo (Phase C5).

Runs the full pipeline for Lena / Baboon / Peppers (256x256 grayscale):
encryption -> reversibility check -> metrics (chi-square, H/V/D correlation,
entropy, NPCR/UACI) -> key sensitivity (S-Box difference rate over 100 keys
and cipher-level NPCR under a 1-LSB key change) -> PDF figures (grayscale,
300 dpi) into ``figures_out/`` and a machine-checkable ``results_summary.md``.

Every source of randomness is seeded or derived deterministically from
PARAMS below; re-running this script must reproduce identical numbers.
"""

from __future__ import annotations

import hashlib
import json
import platform
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image

import encrypt as enc
import key_sensitivity
import metrics
import sbox_gen
from chaos_map import default_prime

# ------------------------------------------------------------------ PARAMS
PARAMS = {
    "global_seed": 20250829,        # seeds correlation sampling / NPCR flip
    "p": 8,                         # fixed-point precision (8-bit demo path)
    "key_hex": "2b7e151628aed2a6abf7158809cf4f3c",  # 128-bit demo key
    "r_min": 0.05,                  # key schedule: safe interval for r
    "r_max": 0.95,
    "q": None,                      # Algorithm 1 prime; None -> largest < 2^p
    "delta_max": sbox_gen.DELTA_MAX,  # S-Box differential uniformity filter
    "corr_pairs": 5000,             # adjacent pixel pairs per direction
    "sbox_sens_trials": 100,        # S-Box level key-sensitivity repeats
    "npcr_flips": 3,                # NPCR/UACI: # of single-pixel flip trials
    "images": ["lena", "baboon", "peppers"],
}

DEMO_DIR = Path(__file__).resolve().parent
IMG_DIR = DEMO_DIR / "images"
FIG_DIR = DEMO_DIR / "figures_out"


def load_image(name: str) -> np.ndarray:
    img = Image.open(IMG_DIR / f"{name}_256.png")
    arr = np.asarray(img, dtype=np.uint8)
    assert arr.shape == (256, 256), f"{name}: unexpected shape {arr.shape}"
    return arr


def run_image(name: str) -> dict:
    """Full per-image experiment; returns the record dict."""
    key = bytes.fromhex(PARAMS["key_hex"])
    p = PARAMS["p"]
    plain = load_image(name)

    t0 = time.time()
    art = enc.generate_artifacts(key, plain.shape, p=p,
                                 delta_max=PARAMS["delta_max"])
    cipher = enc.encrypt(plain, art)

    # Reversibility: fresh identical artifacts, decrypt, exact comparison.
    art_dec = enc.generate_artifacts(key, plain.shape, p=p,
                                     delta_max=PARAMS["delta_max"])
    decrypted = enc.decrypt(cipher, art_dec)
    reversible = bool(np.array_equal(decrypted, plain))

    # NPCR / UACI: average over several single-pixel flips, P' = P with one
    # pixel toggled; flip positions drawn reproducibly from global_seed.
    # Artifacts depend only on (key, shape), so the same artifact set is
    # reused for P' -- this is exactly the standard differential setting.
    rng = np.random.default_rng(PARAMS["global_seed"])
    npcrs, uacis = [], []
    for _ in range(PARAMS["npcr_flips"]):
        mod = plain.copy()
        fr = int(rng.integers(0, plain.shape[0]))
        fc = int(rng.integers(0, plain.shape[1]))
        mod[fr, fc] ^= 1
        cipher2 = enc.encrypt(mod, art)
        npcrs.append(metrics.npcr(cipher, cipher2))
        uacis.append(metrics.uaci(cipher, cipher2))
    npcr_v = float(np.mean(npcrs))
    uaci_v = float(np.mean(uacis))

    seed = PARAMS["global_seed"]
    n_pairs = PARAMS["corr_pairs"]
    rec = {
        "image": name,
        "reversible": reversible,
        "entropy_plain": metrics.entropy(plain),
        "entropy_cipher": metrics.entropy(cipher),
        "chi2_plain": metrics.histogram_chi2(plain),
        "chi2_cipher": metrics.histogram_chi2(cipher),
        "corr": {d: {"plain": metrics.adjacent_correlation(plain, d, n_pairs, seed),
                     "cipher": metrics.adjacent_correlation(cipher, d, n_pairs, seed)}
                 for d in "HVD"},
        "npcr": npcr_v,
        "uaci": uaci_v,
        "key_sens_npcr": key_sensitivity.cipher_npcr_under_key_perturbation(
            plain, key, p=p, delta_max=PARAMS["delta_max"]),
        "sbox_tries_mean": float(np.mean(art.sbox_tries)),
        "sbox_tries_max": int(np.max(art.sbox_tries)),
        "prng8_guard_events": art.guard_events,
        "weak_key_events": art.weak_key_events,
        "cipher_sha256": hashlib.sha256(cipher.tobytes()).hexdigest(),
        "elapsed_s": round(time.time() - t0, 2),
    }
    return rec, plain, cipher, decrypted


# ------------------------------------------------------------------ figures
def make_figures(per_image: dict, sens: dict) -> list[str]:
    """Grayscale academic figures at 300 dpi; returns file names."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    FIG_DIR.mkdir(exist_ok=True)
    plt.rcParams.update({
        "font.size": 8, "axes.titlesize": 8, "axes.labelsize": 8,
        "figure.dpi": 300, "savefig.dpi": 300,
    })
    names = PARAMS["images"]
    out = []

    # 1. plain / cipher / decrypted triptych
    fig, axes = plt.subplots(3, 3, figsize=(6.8, 6.8))
    cols = ["Plain", "Cipher", "Decrypted"]
    for i, name in enumerate(names):
        plain, cipher, dec = per_image[name]["arrays"]
        for j, (img, cap) in enumerate(zip((plain, cipher, dec), cols)):
            ax = axes[i, j]
            ax.imshow(img, cmap="gray", vmin=0, vmax=255)
            ax.set_xticks([]); ax.set_yticks([])
            if i == 0:
                ax.set_title(cap)
            if j == 0:
                ax.set_ylabel(name.capitalize())
    fig.tight_layout()
    f = "fig_triptych.pdf"
    fig.savefig(FIG_DIR / f); plt.close(fig); out.append(f)

    # 2. histograms (plain vs cipher)
    fig, axes = plt.subplots(3, 2, figsize=(6.8, 6.2))
    for i, name in enumerate(names):
        plain, cipher, _ = per_image[name]["arrays"]
        for j, img in enumerate((plain, cipher)):
            ax = axes[i, j]
            ax.hist(img.reshape(-1), bins=256, range=(0, 256),
                    color="0.25", edgecolor="none")
            ax.set_xlim(0, 255)
            if i == 0:
                ax.set_title("Plain" if j == 0 else "Cipher")
            if j == 0:
                ax.set_ylabel(name.capitalize())
    fig.tight_layout()
    f = "fig_histograms.pdf"
    fig.savefig(FIG_DIR / f); plt.close(fig); out.append(f)

    # 3. correlation scatter (horizontal direction), plain vs cipher
    fig, axes = plt.subplots(3, 2, figsize=(6.8, 6.2))
    seed = PARAMS["global_seed"]
    for i, name in enumerate(names):
        plain, cipher, _ = per_image[name]["arrays"]
        for j, img in enumerate((plain, cipher)):
            a, b = metrics.sample_pairs(img, "H", PARAMS["corr_pairs"], seed)
            ax = axes[i, j]
            ax.scatter(a, b, s=0.3, c="0.2", alpha=0.3, linewidths=0)
            ax.set_xlim(0, 255); ax.set_ylim(0, 255)
            if i == 0:
                ax.set_title("Plain" if j == 0 else "Cipher")
            if j == 0:
                ax.set_ylabel(name.capitalize())
    fig.tight_layout()
    f = "fig_correlation.pdf"
    fig.savefig(FIG_DIR / f); plt.close(fig); out.append(f)

    # 4. key sensitivity: S-Box difference-rate histogram + cipher NPCR bars
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.8, 2.8))
    rates = np.asarray(sens["sbox_rates"]) * 100.0
    ax1.hist(rates, bins=20, color="0.3", edgecolor="black", linewidth=0.4)
    ax1.set_xlabel("S-Box element difference rate (%)")
    ax1.set_ylabel("Count")
    ax1.set_title(f"(a) x0 + 1 LSB, {len(rates)} trials\n"
                  f"mean={rates.mean():.2f}%, var={rates.var():.3f}")
    npcrs = [per_image[n]["record"]["key_sens_npcr"] for n in names]
    ax2.bar(range(len(names)), npcrs, color="0.3", edgecolor="black",
            linewidth=0.4, width=0.5)
    ax2.set_xticks(range(len(names)))
    ax2.set_xticklabels([n.capitalize() for n in names])
    ax2.set_ylabel("NPCR (%)")
    ax2.set_ylim(98.5, 100.0)
    ax2.set_title("(b) cipher NPCR, quantized $x_0$ + 1 LSB")
    for x, v in enumerate(npcrs):
        ax2.text(x, v + 0.02, f"{v:.2f}", ha="center", fontsize=7)
    fig.tight_layout()
    f = "fig_key_sensitivity.pdf"
    fig.savefig(FIG_DIR / f); plt.close(fig); out.append(f)

    return out


# ------------------------------------------------------------------ report
def write_summary(records: list[dict], sens: dict, figures: list[str],
                  image_hashes: dict) -> Path:
    import matplotlib
    env = {
        "python": platform.python_version(),
        "numpy": np.__version__,
        "PIL": Image.__version__,
        "matplotlib": matplotlib.__version__,
        "platform": platform.platform(),
    }
    params = dict(PARAMS)
    params["q"] = default_prime(PARAMS["p"]) if PARAMS["q"] is None else PARAMS["q"]
    digest_src = json.dumps({"params": params, "records": records,
                             "sens": {k: v for k, v in sens.items()
                                      if k != "sbox_rates"}},
                            sort_keys=True).encode()
    results_hash = hashlib.sha256(digest_src).hexdigest()

    lines = []
    lines.append("# results_summary.md — 可复现实验结果汇总\n")
    lines.append("> **状态：待用户验算（TODO-CHECK）**。"
                 "本文件数值尚未人工复核，写入 document 前必须通过验算闸门"
                 "（revision_plan C5）。\n")
    lines.append("## 环境版本 Environment\n")
    for k, v in env.items():
        lines.append(f"- {k}: `{v}`")
    lines.append("\n## 参数 Parameters（run_demo.py PARAMS）\n")
    lines.append("```json")
    lines.append(json.dumps(params, indent=2, ensure_ascii=False))
    lines.append("```")
    lines.append("\n## 测试图像 SHA256\n")
    for name, sha in image_hashes.items():
        lines.append(f"- {name}_256.png: `{sha}`")
    lines.append("（来源见 `images/SOURCES.md`）")
    lines.append("\n## 每图指标 Per-image metrics\n")
    lines.append("| Image | Entropy plain | Entropy cipher | χ² plain | χ² cipher "
                 "| corr H p/c | corr V p/c | corr D p/c | NPCR% | UACI% "
                 "| key-sens NPCR% | reversible |")
    lines.append("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for r in records:
        lines.append(
            f"| {r['image']} | {r['entropy_plain']:.4f} | "
            f"{r['entropy_cipher']:.4f} | {r['chi2_plain']:.1f} | "
            f"{r['chi2_cipher']:.1f} | "
            f"{r['corr']['H']['plain']:.4f}/{r['corr']['H']['cipher']:.4f} | "
            f"{r['corr']['V']['plain']:.4f}/{r['corr']['V']['cipher']:.4f} | "
            f"{r['corr']['D']['plain']:.4f}/{r['corr']['D']['cipher']:.4f} | "
            f"{r['npcr']:.4f} | {r['uaci']:.4f} | {r['key_sens_npcr']:.4f} | "
            f"{'YES' if r['reversible'] else 'NO'} |")
    lines.append("\n### 实现层面记录（诊断用）\n")
    lines.append("| Image | S-Box tries mean/max | PRNG8 guard events "
                 "| weak-key events | cipher SHA256 | elapsed s |")
    lines.append("|---|---|---|---|---|---|")
    for r in records:
        lines.append(f"| {r['image']} | {r['sbox_tries_mean']:.2f}/"
                     f"{r['sbox_tries_max']} | {r['prng8_guard_events']} | "
                     f"{r['weak_key_events']} | `{r['cipher_sha256'][:16]}…` | "
                     f"{r['elapsed_s']} |")
    lines.append("\n## 密钥灵敏度 Key sensitivity\n")
    lines.append(f"- S-Box 级（x0 量化值扰动 1 LSB = 2^-8，{sens['n_trials']} 次重复）: "
                 f"元素相异率 mean = **{sens['sbox_mean']*100:.2f}%**, "
                 f"variance = **{sens['sbox_var']:.6f}**（比例单位）；"
                 f"其中完全同步（相异率 < 1%）的密钥占比 "
                 f"**{sens['sbox_sync_frac']*100:.0f}%**。")
    lines.append("  注 1：理想雪崩下两个 S-Box 近似独立随机置换，同位置元素相同"
                 "概率 1/256，期望相异率 ≈ 99.61%（非 revision_plan 估计的 ~50%）。")
    lines.append("  注 2（**重要发现，建议写入 document**）：分布呈双峰——大多数密钥"
                 "相异率 ≈99%+，但约 1~2 成密钥出现两条轨道**精确合并**"
                 "（S-Box 完全相同）。原因：p=8 定点下 eq:quantum_modi 的扰动项"
                 " 2^6·z_{n−1} mod 1 只保留 z 的低 2 bit，骨干项差异（<2^-8）"
                 "被 floor 量化吸收，x0±1LSB 的两条轨道在第 1 步即精确碰撞，"
                 "之后永久同步。浮点实现中精确碰撞概率为零。"
                 "这是 8-bit 严格定点下该映射的固有性质。")
    lines.append("  注 3：p=8 时 128-bit 原始密钥的单比特翻转不改变量化后的 "
                 "(X0,Y0,Z0,R)（只有每个 32-bit 字段的高 8 bit 有效），故密图级"
                 "实验的 1 LSB 扰动施加在量化后的 X0 上（dx0=1）——这本身即是"
                 "有效密钥空间在定点下收缩的直接证据。")
    for r in records:
        lines.append(f"- 密图级（量化 X0 + 1 LSB，{r['image']}）: "
                     f"NPCR = **{r['key_sens_npcr']:.4f}%**")
    lines.append("\n## 已知实现注记\n")
    lines.append("- **定点算术模型**：映射右端在宽整数累加器中精确计算，仅在输出"
                 "处向 Q0.p 做一次 floor 量化（对应 document 中 \"assumes a 32-bit "
                 "arithmetic unit\" 的硬件模型）。逐乘floor截断的 bit-true 变体"
                 "在 p=8 下会因系统性向下漂移退化（x 态 16% 为 0），已弃用；"
                 "宽累加器模型与双精度参考（状态量化）统计一致。")
    lines.append("- **Algorithm 4 定点吸收态**：严格整数算术中 accumulator 的"
                 "2-adic 赋值单调不减，一旦 mod 256 = 0 即永久为 0（浮点实现中"
                 "概率为零，故原文 NIST 结果不受影响）。demo 采用最小确定性适配："
                 "输入字强制为奇数（x_n|1），accumulator 永远非零，吸收态不可达；"
                 "另保留 safety-net guard（触发次数见上表，奇数输入下为 0）。"
                 "**此发现建议写入 document 的实现注记。**")
    lines.append("- **扩散为两轮 S-P-D**：单轮（替换→置乱→XOR 链）的扩散是 "
                 "GF(2) 线性的，单像素差异以常量掩码传播，NPCR 理论值仅 ~50%"
                 "（实测 26%~99% 随翻转位置奇偶漂移）；demo 采用两轮（第二轮"
                 "替换打破线性，链方向正/反各一），达到文献区间。"
                 "document 新增 Sec 8 的算法环境应按两轮版本撰写。")
    lines.append("- NPCR/UACI：对 npcr_flips 个随机单像素翻转取平均"
                 "（位置由 global_seed 决定），P 与 P' 共享同一密钥/工件。")
    lines.append("\n## 输出文件\n")
    for f in figures:
        lines.append(f"- `figures_out/{f}`")
    lines.append(f"\n## 结果哈希\n\n- results hash (params+records, SHA256): "
                 f"`{results_hash}`\n")
    path = DEMO_DIR / "results_summary.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path


def main() -> None:
    t0 = time.time()
    image_hashes = {}
    for name in PARAMS["images"]:
        image_hashes[name] = hashlib.sha256(
            (IMG_DIR / f"{name}_256.png").read_bytes()).hexdigest()

    per_image = {}
    for name in PARAMS["images"]:
        rec, plain, cipher, dec = run_image(name)
        per_image[name] = {"record": rec, "arrays": (plain, cipher, dec)}
        r = rec
        print(f"[{name}] entropy={r['entropy_cipher']:.4f} "
              f"NPCR={r['npcr']:.4f}% UACI={r['uaci']:.4f}% "
              f"reversible={r['reversible']} ({r['elapsed_s']}s)")
        if not r["reversible"]:
            raise SystemExit(f"FATAL: decryption mismatch for {name}")

    mean, var, rates = key_sensitivity.sbox_sensitivity(
        PARAMS["sbox_sens_trials"], p=PARAMS["p"],
        seed=PARAMS["global_seed"], delta_max=PARAMS["delta_max"])
    sync_frac = sum(1 for v in rates if v < 0.01) / len(rates)
    sens = {"n_trials": PARAMS["sbox_sens_trials"], "sbox_mean": mean,
            "sbox_var": var, "sbox_rates": rates, "sbox_sync_frac": sync_frac}
    print(f"[key-sens] S-Box diff rate mean={mean*100:.2f}% var={var:.6f}")

    figures = make_figures(per_image, sens)
    path = write_summary([per_image[n]["record"] for n in PARAMS["images"]],
                         sens, figures, image_hashes)
    print(f"figures -> {FIG_DIR} ({len(figures)} files)")
    print(f"summary -> {path}")
    print(f"total elapsed {time.time() - t0:.1f}s")


if __name__ == "__main__":
    sys.exit(main())
