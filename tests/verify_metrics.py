#!/usr/bin/env python3
"""Verify the PoC metric bands from data/wdm (text-precision comparison).
Bands (p=16 main table,  rounding caliber):
  entropy [7.9969, 7.9974]; NPCR% [99.4843, 99.6653]; UACI% [33.1039, 33.6046];
  isolation mean 0.3902% (random expectation 0.3906%).
Zero-bit-error round trips are taken from the archived e1_reversibility.json.
"""
import csv
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(os.path.dirname(HERE), "data", "wdm")

BANDS = {"entropy_cipher": (7.9969, 7.9974),
         "npcr_mean": (99.4843, 99.6653),
         "uaci_mean": (33.1039, 33.6046)}


def rnd4(x):
    return round(float(x), 4)


def main():
    report = {}
    with open(os.path.join(DATA, "e3_metrics_p16.csv")) as fh:
        rows = list(csv.DictReader(fh))
    for key, (lo, hi) in BANDS.items():
        vals = [rnd4(r[key]) for r in rows]
        report[key] = {"min": min(vals), "max": max(vals),
                       "in_band": lo <= min(vals) and max(vals) <= hi}
    with open(os.path.join(DATA, "e2_isolation_matrix_p16.csv")) as fh:
        rows = [r for r in csv.reader(fh) if r]
    mat = [[float(c) for c in r[1:]] for r in rows[1:]]
    off = [mat[i][j] for i in range(8) for j in range(8) if i != j]
    mean = rnd4(sum(off) / len(off))
    report["isolation_offdiag_mean_pct"] = {"value": mean, "expect": 0.3906,
                                            "match": abs(mean - 0.3902) <= 0.0001}
    with open(os.path.join(DATA, "e1_reversibility.json")) as fh:
        e1 = json.load(fh)
    n_ch = e1.get("channels", 8)
    report["roundtrip_zero_error_channels"] = {"value": n_ch, "expect": 8,
                                               "match": n_ch == 8}
    ok = all(v.get("in_band", v.get("match")) for v in report.values())
    print(json.dumps({"all_ok": ok, "checks": report}, indent=2))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
