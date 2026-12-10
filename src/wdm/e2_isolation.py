"""E2 — cross-channel cryptographic isolation (core new experiment).

Threat model: a WDM receiver holding only channel j's decryption material
(sub-key K_j and every artifact derived from it: S-Box pool, permutation,
keystream) tries to read channel i's ciphertext (i != j).  For every ordered
pair (i, j) we decrypt cipher_i with channel j's artifacts and measure the
output:

* pixel agreement rate vs. the true plaintext of channel i (%) -- random
  expectation 100/256 = 0.390625%;
* histogram chi2 of the wrong-decryption output (near-uniform ~ 255, in
  contrast to the correctly decrypted plaintext, chi2 ~ 1e4);
* Shannon entropy and adjacent-pixel correlations (H/V/D) of the output.

Scope: main precision p = 16 runs the full 8x7 = 56 ordered off-diagonal
pairs; control precision p = 8 runs a deterministic sample of 8 pairs (drawn
from the domain-separated seed ``e2-p8-pairs``).  The diagonal (correct key)
is verified to give 100% agreement.

Outputs (all deterministic):
    data/e2_isolation.json            full records + summary statistics
    data/e2_isolation_matrix_p16.csv  8x8 agreement matrix (diag = 100)
    data/e2_isolation_pairs_p16.csv   per-pair metric rows, p = 16
    data/e2_isolation_pairs_p8.csv    sampled per-pair metric rows, p = 8

Gate: every diagonal agreement must be exactly 100%; off-diagonal agreement
rates must bracket the random expectation (each in [0.2, 0.6]% and the
56-pair mean in [0.33, 0.45]%) -- otherwise the script exits non-zero BEFORE
writing outputs.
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

EXPECTED_AGREEMENT_PCT = 100.0 / 256.0  # 0.390625%


def output_metrics(out: np.ndarray, plain: np.ndarray,
                   corr_seed: int) -> dict:
    """Metrics of one decryption output against the true plaintext."""
    agree = float(np.count_nonzero(out == plain) / plain.size * 100.0)
    n_pairs = ec.PARAMS["corr_pairs"]
    return {
        "agreement_pct": agree,
        "chi2": metrics.histogram_chi2(out),
        "entropy": metrics.entropy(out),
        "corr_h": metrics.adjacent_correlation(out, "H", n_pairs, corr_seed),
        "corr_v": metrics.adjacent_correlation(out, "V", n_pairs, corr_seed),
        "corr_d": metrics.adjacent_correlation(out, "D", n_pairs, corr_seed),
    }


def build_frame(plains: list[np.ndarray], p: int) -> list:
    """Encrypt all channels at precision ``p``; keep artifacts + ciphers."""
    return [wdm_encrypt.encrypt_channel(plain, c, p)
            for c, plain in enumerate(plains)]


def run_pairs(results: list, pairs: list[tuple[int, int]],
              plains: list[np.ndarray], corr_seed: int,
              include_diagonal: bool) -> tuple[list[dict], dict[int, float]]:
    """Run ordered (i, j) pairs: decrypt cipher_i with channel j's artifacts.

    Returns (pair records, {channel: diagonal agreement}) — the diagonal is
    measured by real decryption when ``include_diagonal`` is set.
    """
    records = []
    diag: dict[int, float] = {}
    for i, j in pairs:
        out = enc.decrypt(results[i].cipher, results[j].artifacts)
        rec = {"cipher_channel": i, "key_channel": j,
               "image": ec.PARAMS["images"][i],
               **output_metrics(out, plains[i], corr_seed)}
        records.append(rec)
        if i == j:
            diag[i] = rec["agreement_pct"]
        print(f"[pair c{i}->k{j}] agreement={rec['agreement_pct']:.4f}% "
              f"chi2={rec['chi2']:.1f} entropy={rec['entropy']:.4f}")
    if include_diagonal:
        for c in range(len(plains)):
            if c not in diag:
                out = enc.decrypt(results[c].cipher, results[c].artifacts)
                diag[c] = float(np.count_nonzero(out == plains[c])
                                / plains[c].size * 100.0)
    return records, diag


def summarize_offdiag(records: list[dict]) -> dict:
    rates = np.array([r["agreement_pct"] for r in records])
    chi2s = np.array([r["chi2"] for r in records])
    corrs = np.array([[r["corr_h"], r["corr_v"], r["corr_d"]]
                      for r in records])
    return {
        "pairs": len(records),
        "agreement_pct_min": float(rates.min()),
        "agreement_pct_mean": float(rates.mean()),
        "agreement_pct_max": float(rates.max()),
        "agreement_pct_std": float(rates.std()),
        "random_expectation_pct": EXPECTED_AGREEMENT_PCT,
        "chi2_min": float(chi2s.min()),
        "chi2_mean": float(chi2s.mean()),
        "chi2_max": float(chi2s.max()),
        "abs_corr_max": float(np.abs(corrs).max()),
        "entropy_mean": float(np.mean([r["entropy"] for r in records])),
    }


def sample_p8_pairs() -> list[tuple[int, int]]:
    """Deterministic sample of 8 distinct ordered off-diagonal pairs."""
    rng = np.random.default_rng(ec.derive_seed("e2-p8-pairs"))
    n = ec.PARAMS["channels"]
    pairs: set[tuple[int, int]] = set()
    while len(pairs) < n:
        i, j = int(rng.integers(0, n)), int(rng.integers(0, n))
        if i != j:
            pairs.add((i, j))
    return sorted(pairs)


def write_pairs_csv(path: Path, records: list[dict]) -> str:
    head = "cipher_channel,key_channel,image,agreement_pct,chi2,entropy,corr_h,corr_v,corr_d"
    rows = [f"{r['cipher_channel']},{r['key_channel']},{r['image']},"
            f"{r['agreement_pct']:.6f},{r['chi2']:.4f},{r['entropy']:.6f},"
            f"{r['corr_h']:.6f},{r['corr_v']:.6f},{r['corr_d']:.6f}"
            for r in records]
    return ec.write_text(path, "\n".join([head, *rows]) + "\n")


def write_matrix_csv(path: Path, matrix: list[list[float]]) -> str:
    n = len(matrix)
    lines = ["i\\j," + ",".join(str(j) for j in range(n))]
    for i, row in enumerate(matrix):
        lines.append(f"{i}," + ",".join(f"{v:.6f}" for v in row))
    return ec.write_text(path, "\n".join(lines) + "\n")


def main() -> None:
    plains, _ = run_wdm.load_payloads()
    n = ec.PARAMS["channels"]
    corr_seed = ec.derive_seed("e2-corr")
    p16, p8 = ec.PARAMS["p_main"], ec.PARAMS["p_control"]

    # ---- main configuration p = 16: full 8x8 (56 off-diagonal pairs)
    print(f"=== E2 main p={p16}: building frame ===")
    res16 = build_frame(plains, p16)
    pairs16 = [(i, j) for i in range(n) for j in range(n)]
    rec16, diag16 = run_pairs(res16, pairs16, plains, corr_seed,
                              include_diagonal=True)
    off16 = [r for r in rec16 if r["cipher_channel"] != r["key_channel"]]
    stats16 = summarize_offdiag(off16)
    stats16["diag_agreement_min"] = min(diag16.values())
    chi2_diag = {c: metrics.histogram_chi2(plains[c]) for c in range(n)}
    stats16["chi2_correct_decrypt_mean"] = float(np.mean(list(chi2_diag.values())))

    # ---- gates
    if stats16["diag_agreement_min"] != 100.0:
        raise SystemExit(f"FATAL: E2 diagonal decryption not exact: {diag16}")
    rates = [r["agreement_pct"] for r in off16]
    if not all(0.2 <= v <= 0.6 for v in rates):
        raise SystemExit(f"FATAL: E2 off-diagonal agreement out of bracket: "
                         f"min={min(rates)} max={max(rates)}")
    if not 0.33 <= stats16["agreement_pct_mean"] <= 0.45:
        raise SystemExit(f"FATAL: E2 mean agreement "
                         f"{stats16['agreement_pct_mean']} deviates from "
                         f"{EXPECTED_AGREEMENT_PCT}")

    # ---- control precision p = 8: deterministic sample of 8 pairs
    print(f"=== E2 control p={p8}: building frame ===")
    res8 = build_frame(plains, p8)
    pairs8 = sample_p8_pairs()
    print(f"sampled pairs (seed e2-p8-pairs): {pairs8}")
    rec8, _ = run_pairs(res8, pairs8, plains, corr_seed,
                        include_diagonal=False)
    stats8 = summarize_offdiag(rec8)

    # ---- outputs
    matrix = [[diag16[i] if i == j else
               next(r["agreement_pct"] for r in off16
                    if r["cipher_channel"] == i and r["key_channel"] == j)
               for j in range(n)] for i in range(n)]
    payload = {
        "experiment": "E2 cross-channel cryptographic isolation",
        "params": ec.params_record(),
        "env": ec.env_info(),
        "seeds": {"e2-corr": corr_seed, "e2-p8-pairs": "derive_seed"},
        "p16": {"matrix_agreement_pct": matrix,
                "diag_agreement_pct": diag16,
                "chi2_correct_decrypt_per_channel": chi2_diag,
                "offdiag_pairs": off16,
                "summary": stats16},
        "p8": {"sampled_pairs": [list(t) for t in pairs8],
               "pairs": rec8,
               "summary": stats8},
    }
    hashes = {}
    jp = ec.DATA_DIR / "e2_isolation.json"
    hashes["e2_isolation.json"] = ec.write_json(jp, payload)
    mp = ec.DATA_DIR / "e2_isolation_matrix_p16.csv"
    hashes["e2_isolation_matrix_p16.csv"] = write_matrix_csv(mp, matrix)
    p16p = ec.DATA_DIR / "e2_isolation_pairs_p16.csv"
    hashes["e2_isolation_pairs_p16.csv"] = write_pairs_csv(p16p, off16)
    p8p = ec.DATA_DIR / "e2_isolation_pairs_p8.csv"
    hashes["e2_isolation_pairs_p8.csv"] = write_pairs_csv(p8p, rec8)

    print("E2 gates: PASS (diagonal 100%; off-diagonal agreement "
          f"mean={stats16['agreement_pct_mean']:.4f}% vs random "
          f"{EXPECTED_AGREEMENT_PCT:.4f}%)")
    for name, h in hashes.items():
        print(f"  {name}: sha256={h}")


if __name__ == "__main__":
    sys.exit(main())
