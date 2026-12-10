#!/usr/bin/env python3
"""T4: regenerate the three WDM figures from CSVs via the Gate-verified
make_wdm_figures.py (Gate enforces CSV <-> logged-value consistency), then
verify all three PDFs are written and rasterize cleanly."""
import contextlib
import io
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "src", "wdm"))


def main():
    import make_wdm_figures as mwf
    from PIL import Image
    out = Path(tempfile.mkdtemp())
    orig = mwf.FIG_OUT
    mwf.FIG_OUT = out
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            mwf.main()
    finally:
        mwf.FIG_OUT = orig
    names = ["wdm_isolation.pdf", "wdm_pool_consumption.pdf",
             "wdm_channel_metrics.pdf"]
    report = {}
    ok_all = True
    for name in names:
        p = out / name
        with tempfile.TemporaryDirectory() as td:
            subprocess.run(["pdftoppm", "-png", "-r", "60", str(p),
                            os.path.join(td, "x")], check=True)
            png = [f for f in os.listdir(td) if f.endswith(".png")][0]
            arr = np.asarray(Image.open(os.path.join(td, png)).convert("L"))
        ok = p.stat().st_size > 1000 and float(arr.std()) > 1.0
        report[name] = {"match": ok, "bytes": p.stat().st_size,
                        "std": round(float(arr.std()), 2)}
        ok_all &= ok
    print({"all_ok": ok_all, "figures": report})
    sys.exit(0 if ok_all else 1)


if __name__ == "__main__":
    main()
