"""E3 — per-channel encryption-quality metrics of the WDM frame.

For each channel's payload ciphertext: Shannon entropy, histogram chi2,
adjacent-pixel correlations (H/V/D, ``corr_pairs`` sampled pairs per
direction, sampling seed derived from ``global_seed``), and NPCR/UACI as the
mean of ``npcr_flips`` single-pixel (1-LSB) flips whose positions are drawn
from the domain-separated seed ``e3-npcr`` in channel order.  P and P' share
identical artifacts (same convention as ``run_demo.py`` / ``run_wdm.py``).

Main configuration p = 16 reports all 8 channels; control p = 8 reports the
same table for comparison.

Outputs (all deterministic):
    data/e3_metrics.json              full records (both precisions)
    data/e3_metrics_p16.csv           main table, CSV
    data/e3_metrics_p8.csv            control table, CSV
    tables/e3_per_channel_metrics.document booktabs fragment (both tables,
                                      ready for \\input in the work)

Gate: every channel must round-trip error-free (the table describes a
working cipher); otherwise the script exits non-zero BEFORE writing.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

import e123_common as ec
import encrypt as enc
import metrics
import run_wdm
import wdm_encrypt


def channel_record(plain: np.ndarray, c: int, p: int,
                   flip_rng: np.random.Generator, corr_seed: int) -> dict:
    """Encrypt channel ``c`` and compute its cipher-quality metrics."""
    errors, res = wdm_encrypt.roundtrip_channel(plain, c, p)
    if errors != 0:
        raise SystemExit(f"FATAL: E3 channel {c} not reversible at p={p} "
                         f"({errors} errors); outputs not written")
    cipher = res.cipher
    npcrs, uacis = [], []
    for _ in range(ec.PARAMS["npcr_flips"]):
        mod = plain.copy()
        fr = int(flip_rng.integers(0, plain.shape[0]))
        fc = int(flip_rng.integers(0, plain.shape[1]))
        mod[fr, fc] ^= 1
        cipher2 = enc.encrypt(mod, res.artifacts)
        npcrs.append(metrics.npcr(cipher, cipher2))
        uacis.append(metrics.uaci(cipher, cipher2))
    n_pairs = ec.PARAMS["corr_pairs"]
    rec = {
        "channel": c,
        "frequency_thz": round(res.frequency_thz, 2),
        "image": ec.PARAMS["images"][c],
        "bit_errors": errors,
        "entropy_cipher": metrics.entropy(cipher),
        "chi2_cipher": metrics.histogram_chi2(cipher),
        "corr_h": metrics.adjacent_correlation(cipher, "H", n_pairs, corr_seed),
        "corr_v": metrics.adjacent_correlation(cipher, "V", n_pairs, corr_seed),
        "corr_d": metrics.adjacent_correlation(cipher, "D", n_pairs, corr_seed),
        "npcr_mean": float(np.mean(npcrs)),
        "uaci_mean": float(np.mean(uacis)),
        "npcr_runs": npcrs,
        "uaci_runs": uacis,
        "cipher_sha256": ec.sha256_array(cipher),
    }
    print(f"[p={p} ch{c} {rec['image']:>8}] H={rec['entropy_cipher']:.4f} "
          f"chi2={rec['chi2_cipher']:.1f} rH={rec['corr_h']:+.4f} "
          f"NPCR={rec['npcr_mean']:.4f}% UACI={rec['uaci_mean']:.4f}%")
    return rec


def run_precision(plains: list[np.ndarray], p: int,
                  corr_seed: int) -> list[dict]:
    flip_rng = np.random.default_rng(ec.derive_seed(f"e3-npcr-p{p}"))
    return [channel_record(plain, c, p, flip_rng, corr_seed)
            for c, plain in enumerate(plains)]


def write_csv(path: Path, records: list[dict]) -> str:
    head = ("channel,frequency_thz,image,entropy_cipher,chi2_cipher,"
            "corr_h,corr_v,corr_d,npcr_mean,uaci_mean,cipher_sha256")
    rows = [f"{r['channel']},{r['frequency_thz']:.2f},{r['image']},"
            f"{r['entropy_cipher']:.6f},{r['chi2_cipher']:.4f},"
            f"{r['corr_h']:.6f},{r['corr_v']:.6f},{r['corr_d']:.6f},"
            f"{r['npcr_mean']:.6f},{r['uaci_mean']:.6f},{r['cipher_sha256']}"
            for r in records]
    return ec.write_text(path, "\n".join([head, *rows]) + "\n")


def latex_table(records: list[dict], p: int, label: str,
                caption: str) -> list[str]:
    """One booktabs table float for the given records."""
    lines = [
        f"% --- p = {p} ---",
        "\\begin{table}[!htbp]",
        "  \\centering",
        f"  \\caption{{{caption}}}",
        f"  \\label{{{label}}}",
        "  \\setlength{\\tabcolsep}{4pt}",
        "  \\begin{tabular}{cllccccccc}",
        "    \\toprule",
        "    ch & $f$ (THz) & payload & $H(C)$ & $\\chi^2_C$ & "
        "$r_{\\mathrm{H}}$ & $r_{\\mathrm{V}}$ & $r_{\\mathrm{D}}$ & "
        "NPCR (\\%) & UACI (\\%) \\\\",
        "    \\midrule",
    ]
    for r in records:
        lines.append(
            f"    {r['channel']} & {r['frequency_thz']:.2f} & {r['image']} & "
            f"{r['entropy_cipher']:.4f} & {r['chi2_cipher']:.1f} & "
            f"{r['corr_h']:.4f} & {r['corr_v']:.4f} & {r['corr_d']:.4f} & "
            f"{r['npcr_mean']:.4f} & {r['uaci_mean']:.4f} \\\\")
    lines += [
        "    \\bottomrule",
        "  \\end{tabular}",
        "\\end{table}",
    ]
    return lines


def write_latex(path: Path, rec16: list[dict], rec8: list[dict]) -> str:
    pm, pc = ec.PARAMS["p_main"], ec.PARAMS["p_control"]
    flips = ec.PARAMS["npcr_flips"]
    lines = [
        "% E3 per-channel metrics — auto-generated by e3_metrics.py.",
        "% Deterministic: regenerate with `python3 e3_metrics.py` "
        "(seeds derive from wdm_config.PARAMS['global_seed']).",
        "% Requires \\usepackage{booktabs}. NPCR/UACI: mean of "
        f"{flips} single-pixel (1-LSB) flips per channel;",
        "% correlations: " + str(ec.PARAMS["corr_pairs"])
        + " sampled adjacent pairs per direction.",
        "",
        *latex_table(rec16, pm, "tab:e3_per_channel_p16",
                     f"Per-channel encryption-quality metrics of the WDM "
                     f"frame ($C={ec.PARAMS['channels']}$, main fixed-point "
                     f"precision $p={pm}$)."),
        "",
        *latex_table(rec8, pc, "tab:e3_per_channel_p8",
                     f"Per-channel encryption-quality metrics at the control "
                     f"precision $p={pc}$ (same frame and seeds)."),
        "",
    ]
    return ec.write_text(path, "\n".join(lines))


def main() -> None:
    plains, _ = run_wdm.load_payloads()
    corr_seed = ec.derive_seed("e3-corr")
    p16, p8 = ec.PARAMS["p_main"], ec.PARAMS["p_control"]
    rec16 = run_precision(plains, p16, corr_seed)
    rec8 = run_precision(plains, p8, corr_seed)

    payload = {
        "experiment": "E3 per-channel encryption-quality metrics",
        "params": ec.params_record(),
        "env": ec.env_info(),
        "seeds": {"e3-corr": corr_seed,
                  "e3-npcr-p16": ec.derive_seed(f"e3-npcr-p{p16}"),
                  "e3-npcr-p8": ec.derive_seed(f"e3-npcr-p{p8}")},
        "p16": rec16,
        "p8": rec8,
    }
    hashes = {}
    jp = ec.DATA_DIR / "e3_metrics.json"
    hashes["e3_metrics.json"] = ec.write_json(jp, payload)
    c16 = ec.DATA_DIR / "e3_metrics_p16.csv"
    hashes["e3_metrics_p16.csv"] = write_csv(c16, rec16)
    c8 = ec.DATA_DIR / "e3_metrics_p8.csv"
    hashes["e3_metrics_p8.csv"] = write_csv(c8, rec8)
    tp = ec.TABLES_DIR / "e3_per_channel_metrics.document"
    hashes["e3_per_channel_metrics.document"] = write_latex(tp, rec16, rec8)

    print("E3 gate: PASS (all channels reversible at both precisions)")
    for name, h in hashes.items():
        print(f"  {name}: sha256={h}")


if __name__ == "__main__":
    sys.exit(main())
