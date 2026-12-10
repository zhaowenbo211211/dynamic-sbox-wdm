#!/usr/bin/env python3
""" eps_extract_plcm.py — extract the four PLCM density panels of
0_original/figures/Probability Density_xn.eps (fig:Difference-distribution b,
). MATLAB R2018a EPS; the four data polylines (4000 pts each)
are mapped to x in [0,1] and y normalized per panel (area = 1); the panel
scale factors (x10^-4 / x10^-3) are recorded manually from the rendered PDF.

Usage: eps_extract_plcm.py <in.eps> <out.csv>
"""
import re
import sys

CMD = re.compile(r"^(-?\d+(?:\.\d+)?)\s+(-?\d+(?:\.\d+)?)\s+([ML])$")
PANELS = [("b=0.10", 1e-4), ("b=0.35", 1e-4), ("b=0.60", 1e-4), ("b=0.85", 1e-3)]


def parse_eps(path):
    paths, cur = [], None
    with open(path, "r", errors="replace") as fh:
        for line in fh:
            line = line.strip()
            m = CMD.match(line)
            if m:
                x, y, c = float(m.group(1)), float(m.group(2)), m.group(3)
                if c == "M":
                    if cur:
                        paths.append(cur)
                    cur = [(x, y)]
                elif cur is not None:
                    cur.append((x, y))
            elif line in ("cp", "S", "f", "fs", "n", "GR", "grestore"):
                if cur and len(cur) > 1:
                    paths.append(cur)
                cur = None
    if cur and len(cur) > 1:
        paths.append(cur)
    return paths


def main():
    eps, out = sys.argv[1], sys.argv[2]
    paths = parse_eps(eps)
    curves = sorted((p for p in paths if len(p) > 1000), key=len, reverse=True)[:4]
    if len(curves) != 4:
        sys.exit(f"expected 4 long curves, got {len(curves)}")
    # top panel has the largest device y
    curves.sort(key=lambda p: max(q[1] for q in p), reverse=True)
    with open(out, "w") as fh:
        fh.write("panel,x_n,p_relative_area1,scale_factor,eps_x,eps_y\n")
        for (label, scale), curve in zip(PANELS, curves):
            xs = [q[0] for q in curve]
            x0, x1 = min(xs), max(xs)
            ys = [q[1] for q in curve]
            y0 = min(ys)
            xd = [(q[0] - x0) / (x1 - x0) for q in curve]
            yd = [q[1] - y0 for q in curve]
            area = sum((xd[i + 1] - xd[i]) * (yd[i + 1] + yd[i]) / 2
                       for i in range(len(curve) - 1))
            for (ex, ey), dx, dy in zip(curve, xd, yd):
                fh.write(f"{label},{dx:.8f},{dy / area:.8f},{scale:g},{ex:.3f},{ey:.3f}\n")
    print(f"wrote {out}: 4 panels x 4000 pts, y area-normalized per panel;")


if __name__ == "__main__":
    main()
