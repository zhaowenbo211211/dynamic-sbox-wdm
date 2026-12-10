#!/usr/bin/env python3
""" draw_fullpool_histograms.py — four subfloat-compatible histograms
of the full-pool (25,351) four-metric vectors, publication style (420x315 pt,
boxed axes, inward ticks, Liberation Serif italic labels, dashed reference
lines). New files only; never overwrites existing figures.

Outputs (out/figures/):
  ensemble_nl_fullpool_16bit.pdf      discrete bars, ref line at 100
  ensemble_bicnl_fullpool_16bit.pdf   discrete bars
  ensemble_sac_fullpool_16bit.pdf     fine bins, ref line at 0.5
  ensemble_bicsac_fullpool_16bit.pdf  fine bins, ref line at 0.5
Log-y comparison copies go to outputs/fullpool_metrics/logy/ (NOT figures/).
Bar tables are archived as CSV next to the data.
"""
import csv
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data", "ensemble")
FIGS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "out", "figures")
LOGY = os.path.join(DATA, "logy")
os.makedirs(LOGY, exist_ok=True)

plt.rcParams.update({
    "font.family": "Liberation Serif",
    "font.size": 9,
    "axes.linewidth": 0.8,
    "xtick.direction": "in",
    "ytick.direction": "in",
    "xtick.major.size": 3,
    "ytick.major.size": 3,
})


def load(name):
    with open(os.path.join(DATA, "fullpool_25351_metrics.csv")) as fh:
        return [float(r[name]) for r in csv.DictReader(fh)]


def discrete_bars(values, xlabel, outfile, refline=None, reflabel=None,
                  width_frac=0.7, color="steelblue"):
    freq = {}
    for v in values:
        freq[round(v, 6)] = freq.get(round(v, 6), 0) + 1
    xs = sorted(freq)
    grid = min(b - a for a, b in zip(xs, xs[1:])) if len(xs) > 1 else 1.0
    counts = [freq[x] for x in xs]

    def render(logy, path):
        fig, ax = plt.subplots(figsize=(420 / 72.0, 315 / 72.0))
        ax.bar(xs, counts, width=grid * width_frac, color=color,
               edgecolor="k", linewidth=0.4)
        if refline is not None:
            ax.axvline(refline, color="k", linestyle="--", linewidth=0.8)
            if reflabel:
                ax.text(refline + 0.15, max(counts) * 0.97, reflabel,
                        ha="left", va="top", fontsize=7)
        ax.set_xlabel(xlabel, fontsize=10, style="italic")
        ax.set_ylabel("count", fontsize=10, style="italic")
        if logy:
            ax.set_yscale("log")
        fig.tight_layout(pad=0.6)
        fig.savefig(path)
        plt.close(fig)

    render(False, os.path.join(FIGS, outfile))
    render(True, os.path.join(LOGY, outfile.replace(".pdf", "_logy.pdf")))
    tbl = os.path.join(DATA, outfile.replace(".pdf", "_bars.csv"))
    with open(tbl, "w") as fh:
        fh.write("center,count\n")
        for x, c in zip(xs, counts):
            fh.write(f"{x:g},{c}\n")
    print("wrote", outfile, f"({len(xs)} bars, grid {grid:g})")


def fine_hist(values, bins, xlabel, outfile, refline=None, color="steelblue"):
    lo, hi = min(values), max(values)
    edges = [lo + (hi - lo) * i / bins for i in range(bins + 1)]
    counts = [0] * bins
    for v in values:
        k = min(int((v - lo) / (hi - lo) * bins), bins - 1)
        counts[k] += 1
    centers = [(edges[i] + edges[i + 1]) / 2 for i in range(bins)]

    def render(logy, path):
        fig, ax = plt.subplots(figsize=(420 / 72.0, 315 / 72.0))
        ax.bar(centers, counts, width=(hi - lo) / bins * 0.9,
               color=color, edgecolor="k", linewidth=0.3)
        if refline is not None:
            ax.axvline(refline, color="k", linestyle="--", linewidth=0.8)
        ax.set_xlabel(xlabel, fontsize=10, style="italic")
        ax.set_ylabel("count", fontsize=10, style="italic")
        if logy:
            ax.set_yscale("log")
        fig.tight_layout(pad=0.6)
        fig.savefig(path)
        plt.close(fig)

    render(False, os.path.join(FIGS, outfile))
    render(True, os.path.join(LOGY, outfile.replace(".pdf", "_logy.pdf")))
    tbl = os.path.join(DATA, outfile.replace(".pdf", "_bins.csv"))
    with open(tbl, "w") as fh:
        fh.write("center,count\n")
        for x, c in zip(centers, counts):
            fh.write(f"{x:.8g},{c}\n")
    print("wrote", outfile)


def main():
    # MATLAB default four-color cycle, one distinct color per panel
    c_nl, c_bicnl, c_sac, c_bicsac = ("#0072BD", "#D95319", "#EDB120", "#7E2F8E")
    discrete_bars(load("nl_mean"), "average coordinate nonlinearity",
                  "ensemble_nl_fullpool_16bit.pdf", refline=100, reflabel="100",
                  color=c_nl)
    discrete_bars(load("bicnl_mean"), "average BIC nonlinearity",
                  "ensemble_bicnl_fullpool_16bit.pdf", color=c_bicnl)
    fine_hist(load("sac_mean"), 60, "average SAC",
              "ensemble_sac_fullpool_16bit.pdf", refline=0.5, color=c_sac)
    fine_hist(load("bicsac_mean"), 60, "average BIC-SAC",
              "ensemble_bicsac_fullpool_16bit.pdf", refline=0.5, color=c_bicsac)


if __name__ == "__main__":
    main()
