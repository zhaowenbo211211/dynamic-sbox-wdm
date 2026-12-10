"""Generate the three WDM multi-channel work figures (Phase 4).

Deterministic re-plot of the E2/E3/E4 CSV artifacts in ``./data``; no
simulation is re-run.  Before any figure is written, every plotted number
is re-verified against ``results_e123.md`` / ``results_e45.md`` (the single
source of truth): recorded SHA256 of each CSV, the E2 isolation-matrix
min/mean/max, both E3 per-channel tables, and the E4 per-channel plus
union distinct counts.  Any mismatch aborts without writing figures.
PDF metadata is pinned so two consecutive runs are byte-identical.

Outputs (color, 300 dpi, PDF) to ``./out/figures/``:

* ``wdm_isolation.pdf``        -- E2 8x8 cross-channel isolation matrix;
* ``wdm_pool_consumption.pdf`` -- E4 cumulative distinct S-Box consumption;
* ``wdm_channel_metrics.pdf``  -- E3 per-channel entropy / NPCR / UACI.
"""

from __future__ import annotations

import csv
import hashlib
import re
import sys
from datetime import datetime
from pathlib import Path

import numpy as np

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap

WDM_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(WDM_DIR))

from wdm_config import PARAMS, itu_frequency_thz

DATA = WDM_DIR / "data"
SUM_E123 = WDM_DIR / "results_e123.md"
SUM_E45 = WDM_DIR / "results_e45.md"
FIG_OUT = WDM_DIR / "out" / "figures"

N_CH = PARAMS["channels"]
RANDOM_AGREEMENT_PCT = 100.0 / 256.0  # expected agreement of random outputs

plt.rcParams.update({
    "font.size": 8, "axes.titlesize": 8, "axes.labelsize": 8,
    "figure.dpi": 300, "savefig.dpi": 300,
})

PDF_METADATA = {"CreationDate": datetime(2026, 1, 1)}  # pinned: reproducible PDFs


class Gate:
    """Collect verification mismatches; abort before writing any figure."""

    def __init__(self) -> None:
        self.bad: list[tuple[str, object, object]] = []

    def check(self, label: str, got: object, expected: object) -> None:
        if got != expected:
            self.bad.append((label, got, expected))

    def report_or_die(self) -> None:
        if self.bad:
            for label, got, expected in self.bad:
                print(f"MISMATCH {label}: recomputed={got!r} summary={expected!r}")
            raise SystemExit("FATAL: data files differ from results_e123.md / "
                             "results_e45.md; not writing figures")
        print("verification OK: data/*.csv == results_e123.md / results_e45.md")


def load_rows(name: str) -> list[dict[str, str]]:
    with (DATA / name).open(newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def verify_csv_hashes(gate: Gate) -> None:
    """Every CSV/JSON whose full SHA256 is recorded in a summary file must match."""
    for md in (SUM_E123, SUM_E45):
        text = md.read_text(encoding="utf-8")
        for m in re.finditer(r"`(data/[^`]+)`[^\n]*?`([0-9a-f]{64})`", text):
            rel, expected = m.groups()
            got = hashlib.sha256((WDM_DIR / rel).read_bytes()).hexdigest()
            gate.check(f"sha256 {rel}", got, expected)


def load_isolation_matrix(gate: Gate) -> np.ndarray:
    """E2 matrix; gates diagonal=100 and off-diagonal min/mean/max vs summary."""
    mat = np.loadtxt(DATA / "e2_isolation_matrix_p16.csv", delimiter=",",
                     skiprows=1, usecols=tuple(range(1, 1 + N_CH)))
    gate.check("e2 matrix shape", mat.shape, (N_CH, N_CH))
    eye = np.eye(N_CH, dtype=bool)
    gate.check("e2 diagonal all 100%", bool(np.all(np.diag(mat) == 100.0)), True)
    off = mat[~eye]
    gate.check("e2 off-diagonal count", off.size, N_CH * (N_CH - 1))
    m = re.search(r"min = \*\*([\d.]+)%\*\*，mean = \*\*([\d.]+)%\*\*，"
                  r"max = \*\*([\d.]+)%\*\*", SUM_E123.read_text(encoding="utf-8"))
    gate.check("e2 summary line found", m is not None, True)
    if m is not None:
        got = (f"{off.min():.4f}", f"{off.mean():.4f}", f"{off.max():.4f}")
        gate.check("e2 off-diagonal min/mean/max (%)", got, m.groups())
    return mat


def parse_e3_table(segment: str) -> dict[int, list[str]]:
    rows: dict[int, list[str]] = {}
    for line in segment.splitlines():
        if re.match(r"\| \d+ \|", line):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            rows[int(cells[0])] = cells
    return rows


def verify_e3(gate: Gate) -> tuple[list[dict[str, str]], list[dict[str, str]]]:
    """Both E3 tables of results_e123.md must equal the CSVs, cell by cell."""
    text = SUM_E123.read_text(encoding="utf-8")
    seg16 = text.split("**主表 p=16：**")[1].split("**对照表 p=8：**")[0]
    seg8 = text.split("**对照表 p=8：**")[1]
    out = []
    for tag, seg, name in (("p16", seg16, "e3_metrics_p16.csv"),
                           ("p8", seg8, "e3_metrics_p8.csv")):
        table = parse_e3_table(seg)
        rows = load_rows(name)
        gate.check(f"e3 {tag} row count", len(rows), N_CH)
        for row in rows:
            ch = int(row["channel"])
            got = [
                row["channel"], row["image"],
                f"{float(row['entropy_cipher']):.4f}",
                f"{float(row['chi2_cipher']):.1f}",
                f"{float(row['corr_h']):+.4f}",
                f"{float(row['corr_v']):+.4f}",
                f"{float(row['corr_d']):+.4f}",
                f"{float(row['npcr_mean']):.4f}",
                f"{float(row['uaci_mean']):.4f}",
            ]
            gate.check(f"e3 {tag} ch{ch} row", got, table.get(ch))
            gate.check(f"e3 {tag} ch{ch} ITU frequency",
                       f"{float(row['frequency_thz']):.2f}",
                       f"{itu_frequency_thz(ch):.2f}")
        out.append(rows)
    return out[0], out[1]


def load_consumption(name: str) -> dict[int, list[tuple[int, int, int]]]:
    per: dict[int, list[tuple[int, int, int]]] = {}
    for r in load_rows(name):
        per.setdefault(int(r["channel"]), []).append(
            (int(r["frame"]), int(r["cum_generated"]), int(r["cum_distinct"])))
    for ch in per:
        per[ch].sort()
    return per


def verify_e4(gate: Gate) -> tuple[dict, dict]:
    """E4 pool curves: cum_distinct == cum_generated everywhere; per-channel
    and union totals must equal the tables and union lines of results_e45.md."""
    text = SUM_E45.read_text(encoding="utf-8")
    pool = load_consumption("e4_pool_consumption.csv")
    rowlv = load_consumption("e4_rowlevel_consumption.csv")

    table_re = re.compile(r"^\| (\d) \| (\d+) \| (\d+) \| (\d+) \|", re.M)
    main_seg = text.split("## 主测试")[1].split("## 全行级抽样")[0]
    row_seg = text.split("## 全行级抽样")[1].split("## 筛选尝试次数分布")[0]

    for tag, per, seg, n_frames in (("main", pool, main_seg, 1000),
                                    ("rowlevel", rowlv, row_seg, 100)):
        table = {int(m.group(1)): tuple(int(m.group(k)) for k in (2, 3, 4))
                 for m in table_re.finditer(seg)}
        gate.check(f"e4 {tag} channels", sorted(per), sorted(table))
        for ch, series in per.items():
            frames = [t[0] for t in series]
            gate.check(f"e4 {tag} ch{ch} frames", frames, list(range(n_frames)))
            gate.check(f"e4 {tag} ch{ch} distinct==generated every frame",
                       all(g == d for _, g, d in series), True)
            final_gen, final_dist = series[-1][1], series[-1][2]
            gen, dist, repeats = table[ch]
            gate.check(f"e4 {tag} ch{ch} final generated/distinct",
                       (final_gen, final_dist), (gen, dist))
            gate.check(f"e4 {tag} ch{ch} repeats", final_gen - final_dist, repeats)

    m = re.search(r"8 信道并集 distinct / 总生成: \*\*(\d+) / (\d+)\*\*", text)
    gate.check("e4 main union line found", m is not None, True)
    if m is not None:
        gate.check("e4 main union distinct/generated",
                   (sum(s[-1][2] for s in pool.values()),
                    sum(s[-1][1] for s in pool.values())),
                   (int(m.group(1)), int(m.group(2))))
    m = re.search(r"2 信道并集 distinct / 总生成: \*\*(\d+) / (\d+)\*\*", text)
    gate.check("e4 rowlevel union line found", m is not None, True)
    if m is not None:
        gate.check("e4 rowlevel union distinct/generated",
                   (sum(s[-1][2] for s in rowlv.values()),
                    sum(s[-1][1] for s in rowlv.values())),
                   (int(m.group(1)), int(m.group(2))))
    return pool, rowlv


def channel_ticklabels() -> list[str]:
    return [f"c{c}\n{itu_frequency_thz(c):.2f}" for c in range(N_CH)]


def fig_isolation(mat: np.ndarray) -> plt.Figure:
    """E2 heatmap: diagonal pinned to solid dark blue + '100' annotations; the
    off-diagonal wrong-key agreement uses an absolute 0-1% color scale with
    the random expectation 100/256 marked on the colorbar."""
    eye = np.eye(N_CH, dtype=bool)
    fig, ax = plt.subplots(figsize=(3.7, 3.25))
    im = ax.imshow(np.ma.masked_where(eye, mat), cmap="YlGnBu",
                   vmin=0.0, vmax=1.0)
    ax.imshow(np.ma.masked_where(~eye, mat),
              cmap=ListedColormap(["#08306B"]), vmin=0.0, vmax=1.0)
    ax.set_xticks(range(N_CH),
                  [f"{itu_frequency_thz(c):.2f}" for c in range(N_CH)],
                  fontsize=6.5, rotation=45, ha="right", rotation_mode="anchor")
    ax.set_yticks(range(N_CH), channel_ticklabels(), fontsize=6.5)
    ax.set_xlabel("Decryption key of channel $j$ (THz)")
    ax.set_ylabel("Ciphertext of channel $i$")
    for i in range(N_CH):
        for j in range(N_CH):
            if i == j:
                ax.text(j, i, "100", ha="center", va="center", fontsize=6,
                        fontweight="bold", color="white")
            else:
                ax.text(j, i, f"{mat[i, j]:.2f}", ha="center", va="center",
                        fontsize=6, color="black")
    cbar = fig.colorbar(im, ax=ax, fraction=0.045, pad=0.03)
    cbar.set_ticks([0.0, RANDOM_AGREEMENT_PCT, 1.0])
    cbar.set_ticklabels(["0", f"{RANDOM_AGREEMENT_PCT:.4f}\n(random)", "1"])
    cbar.ax.tick_params(labelsize=6.5, length=2)
    cbar.set_label("Wrong-key pixel agreement (%)", fontsize=7)
    fig.tight_layout()
    return fig


def fig_pool(pool: dict, rowlv: dict) -> plt.Figure:
    """E4 consumption: 8 main curves (all coincident, slope 3/frame) with
    distinct dash styles; inset shows the two row-level curves (slope
    256/frame); the zero-repetition statement sits inside the axes."""
    shades = [f"C{i}" for i in range(8)]
    styles = ["-", "--", "-.", ":", (0, (5, 1)), (0, (3, 1, 1, 1)),
              (0, (3, 2, 1, 2)), (0, (1, 1))]
    fig, ax = plt.subplots(figsize=(3.7, 2.8))
    for ch in range(N_CH):
        frames = [f for f, _, _ in pool[ch]]
        cum = [d for _, _, d in pool[ch]]
        ax.plot(frames, cum, ls=styles[ch], color=shades[ch], lw=1.0,
                label=f"c{ch}")
    ax.set_xlim(0, pool[0][-1][0])
    ax.set_ylim(0, 3150)
    ax.ticklabel_format(style="plain")
    ax.set_xlabel("Frame index")
    ax.set_ylabel("Cumulative distinct S-Boxes")
    ax.legend(ncol=4, fontsize=6, loc="lower right", columnspacing=0.9,
              handlelength=2.4, borderpad=0.4, labelspacing=0.3)
    ax.text(0.97, 0.30, "distinct = generated at every frame;\n"
                        "zero repetitions in 24,000 (main) /\n"
                        "51,200 (row-level) S-Boxes",
            transform=ax.transAxes, ha="right", va="bottom", fontsize=6.5)
    axin = ax.inset_axes([0.08, 0.55, 0.42, 0.38])
    for ch, ls, c in ((0, "-", "C0"), (7, "--", "C3")):
        axin.plot([f for f, _, _ in rowlv[ch]], [d for _, _, d in rowlv[ch]],
                  ls=ls, color=c, lw=0.9)
    axin.set_xlim(0, rowlv[0][-1][0])
    axin.set_ylim(0, 26500)
    axin.ticklabel_format(style="plain")
    axin.set_title("Row-level: c0 / c7", fontsize=6.5, pad=2)
    axin.set_xlabel("Frame index", fontsize=6, labelpad=1)
    axin.set_ylabel("Cum. distinct", fontsize=6, labelpad=1)
    axin.tick_params(labelsize=6, pad=1, length=2)
    fig.tight_layout()
    return fig


def fig_channel_metrics(rows16: list[dict[str, str]],
                        rows8: list[dict[str, str]]) -> plt.Figure:
    """E3 overview: (a) cipher entropy, (b) NPCR, (c) UACI per channel;
    p=16 main series blue filled, p=8 control orange open, ideal reference
    lines dashed red."""
    ch = np.arange(N_CH)
    panels = [
        ("entropy_cipher", 8.0, "ideal = 8", "(a) Cipher entropy $H(C)$ (bits)",
         (7.9964, 8.0004)),
        ("npcr_mean", 99.6094, "ideal 99.6094", "(b) NPCR (%)", (99.55, 99.71)),
        ("uaci_mean", 33.4635, "ideal 33.4635", "(c) UACI (%)", (33.00, 33.80)),
    ]
    fig, axes = plt.subplots(1, 3, figsize=(6.9, 2.3))
    for ax, (key, ideal, ilbl, title, ylim) in zip(axes, panels):
        ax.axhline(ideal, ls="--", lw=0.8, color="C3", zorder=1)
        ax.plot(ch, [float(r[key]) for r in rows16], "-o", color="C0",
                ms=3.2, lw=0.9, mew=0.7, zorder=3, label="$p$ = 16 (main)")
        ax.plot(ch, [float(r[key]) for r in rows8], ":s", color="C1",
                ms=3.2, lw=0.9, mew=0.7, mfc="none", zorder=2,
                label="$p$ = 8 (control)")
        ax.text(-0.45, ideal - 0.02 * (ylim[1] - ylim[0]), ilbl, ha="left",
                va="top", fontsize=6, color="C3", zorder=4,
                bbox=dict(facecolor="white", edgecolor="none", alpha=0.85,
                          pad=0.6))
        ax.set_xlim(-0.5, N_CH - 0.5)
        ax.set_ylim(*ylim)
        ax.set_xticks(ch, [f"c{c}" for c in ch], fontsize=7)
        ax.set_xlabel("Channel")
        ax.set_title(title)
    axes[2].legend(fontsize=6.5, loc="lower right", framealpha=1.0,
                   borderpad=0.5, handlelength=2.0)
    fig.tight_layout()
    return fig


def main() -> None:
    gate = Gate()
    verify_csv_hashes(gate)
    mat = load_isolation_matrix(gate)
    rows16, rows8 = verify_e3(gate)
    pool, rowlv = verify_e4(gate)
    gate.report_or_die()

    FIG_OUT.mkdir(parents=True, exist_ok=True)
    figures = [
        ("wdm_isolation.pdf", fig_isolation(mat)),
        ("wdm_pool_consumption.pdf", fig_pool(pool, rowlv)),
        ("wdm_channel_metrics.pdf", fig_channel_metrics(rows16, rows8)),
    ]
    for name, fig in figures:
        path = FIG_OUT / name
        fig.savefig(path, metadata=PDF_METADATA)
        plt.close(fig)
        print(f"wrote {path} ({path.stat().st_size} bytes)")


if __name__ == "__main__":
    sys.exit(main())
