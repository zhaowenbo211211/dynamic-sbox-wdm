"""E1 — per-channel reversibility of the WDM frame (formal record).

For both precisions (main p = 16 and control p = 8), each of the C = 8
channels is encrypted with its derived sub-key K_c and decrypted with the
identically regenerated artifacts; the recovered image must equal the
payload exactly (zero pixel mismatches, zero bit errors).  This formalizes
the Phase-1 gate of ``run_wdm.py`` as the E1 result record.

Outputs (all deterministic, no wall-clock fields):
    data/e1_reversibility.json   per-channel records + gate verdict

Gate: any nonzero mismatch aborts with a non-zero exit BEFORE the JSON is
written, so a written file always certifies an all-zero run.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

import e123_common as ec
import run_wdm
import wdm_encrypt


def run_precision(plains: list[np.ndarray], p: int) -> list[dict]:
    """Round-trip every channel at precision ``p``; return per-channel records."""
    records = []
    for c, plain in enumerate(plains):
        res = wdm_encrypt.encrypt_channel(plain, c, p)
        recovered = wdm_encrypt.decrypt_frame([res], p)[0]
        pix_mismatch, bit_err = ec.bit_errors(recovered, plain)
        rec = {
            "channel": c,
            "frequency_thz": round(res.frequency_thz, 2),
            "image": ec.PARAMS["images"][c],
            "sub_key_hex": res.sub_key.hex(),
            "pixels": int(plain.size),
            "pixel_mismatches": pix_mismatch,
            "bit_errors": bit_err,
            "reversible": pix_mismatch == 0 and bit_err == 0,
            "plain_sha256": ec.sha256_array(plain),
            "cipher_sha256": ec.sha256_array(res.cipher),
            "recovered_sha256": ec.sha256_array(recovered),
        }
        records.append(rec)
        print(f"[p={p} ch{c} {rec['image']:>8}] pixel_mismatches={pix_mismatch} "
              f"bit_errors={bit_err} reversible={rec['reversible']}")
    return records


def main() -> None:
    plains, _ = run_wdm.load_payloads()
    records = {}
    for p in (ec.PARAMS["p_main"], ec.PARAMS["p_control"]):
        records[f"p{p}"] = run_precision(plains, p)
    all_rec = [r for recs in records.values() for r in recs]
    gate = all(r["reversible"] for r in all_rec)
    if not gate:
        bad = [(r["channel"], r["bit_errors"]) for r in all_rec
               if not r["reversible"]]
        raise SystemExit(f"FATAL: E1 gate failed, non-reversible channels: "
                         f"{bad}; JSON not written")
    payload = {
        "experiment": "E1 per-channel reversibility",
        "params": ec.params_record(),
        "env": ec.env_info(),
        "records": records,
        "summary": {
            "channels": ec.PARAMS["channels"],
            "precisions": [ec.PARAMS["p_main"], ec.PARAMS["p_control"]],
            "total_pixel_mismatches": sum(r["pixel_mismatches"]
                                          for r in all_rec),
            "total_bit_errors": sum(r["bit_errors"] for r in all_rec),
            "gate_all_zero": gate,
        },
    }
    path = ec.DATA_DIR / "e1_reversibility.json"
    digest = ec.write_json(path, payload)
    print(f"E1 gate: PASS (16 round-trips, 0 bit errors)")
    print(f"json -> {path}  sha256={digest}")


if __name__ == "__main__":
    sys.exit(main())
