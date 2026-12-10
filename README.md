# Dynamic S-Box Generation and Per-Wavelength Encryption Toolkit

Open research package: fixed-point chaotic map, precision-adapted PRNG,
conjunctive-filter dynamic S-Box construction, and the per-wavelength
encryption pipeline with metric evaluation. All rights reserved (see
NOTICE.txt). Requires Python 3.x (numpy/scipy/matplotlib) and optionally
MATLAB R2024a (see matlab/README.md).

## Layout

- `src/map/` — 16-bit fixed-point improved quantum chaotic map and key
  schedule (single-power `r = 2^{-i}`, midpoint convention, boundary
  self-checks).
- `src/prng/` — precision-adapted PRNGs (16-bit truncation PRNG; 8-bit
  overflow-aliasing PRNG).
- `src/sbox/` — special-sequence construction with the conjunctive
  rejection filter (`delta_S <= 10` AND `Delta_S > 2`).
- `src/wdm/` — per-wavelength two-round substitution-permutation-XOR
  pipeline, metric evaluation (entropy, NPCR, UACI, chi-square, isolation,
  pool consumption), and figure generators (`make_wdm_figures.py`).
- `src/analysis/` — passive abstract-instruction cycle counting
  (`cycle_counts.py`) and full-pool histogram plotting
  (`draw_fullpool_histograms.py`).
- `matlab/` — serial and parallel full-enumeration drivers over the
  32,640-candidate space (`+chaos` included); NIST SP 800-22 input
  regeneration (`run_nist_input.m`). The NIST STS evaluation itself is
  external; the evaluation data files are **not** distributed — only the
  code that generates the evaluated bit-streams.
- `data/` — experimental artifacts: 25,351 delivered S-Boxes
  (`data/sboxes/sboxes_25351_16bit.npy`), a sample S-Box matrix
  (`data/sboxes/sample_sbox_16bit.csv`), WDM per-channel metrics and
  consumption logs (`data/wdm/`), full-pool four-metric table
  (`data/ensemble/`), and single-session enumeration timing
  (`data/enumeration/`). `data/MANIFEST.sha256` covers every file.
- `tests/` — clean-room verification (below).

## Modules and verification

| Component | Entry point | Artifact / check |
|---|---|---|
| Abstract cycle model | `src/analysis/cycle_counts.py` | prints T1–T6 counts |
| Full enumeration (5-point scaling) | `matlab/run_sbox_full_enumeration_par.m` | `data/enumeration/summary_timing.json` |
| Full-pool four metrics | `src/analysis/draw_fullpool_histograms.py` | `data/ensemble/fullpool_25351_metrics.csv` |
| WDM figures | `src/wdm/make_wdm_figures.py` (Gate-verified) | `data/wdm/*.csv` |
| Per-channel metrics | `src/wdm/e3_metrics.py`, `e2_isolation.py` | `tests/verify_metrics.py` |
| Fixed-point datapath | `tests/verify_fixedpoint.py` | static + runtime assertions |
| NIST SP 800-22 bit-stream inputs | `matlab/run_nist_input.m` | data files not distributed |

## Quick and full modes

- **Quick** (minutes, no MATLAB): `python3 tests/quick_reproduction.py`
  enumerates the first 64 candidates with the conjunctive filter and
  compares against `tests/expected/`; `verify_metrics.py`,
  `verify_fixedpoint.py`, and `sha256sum -c data/MANIFEST.sha256` complete
  the clean-room checks.
- **Full** (~25 min at 6 workers): run `matlab/run_sbox_full_enumeration_par.m`
  (W = 1, 2, 4, 6, 8) to reproduce the 25,351-S-Box enumeration; the
  delivered set is bit-identical to `data/sboxes/sboxes_25351_16bit.npy`
  at every worker count.

## Dataset anchor values

- 25,351 delivered S-Boxes from 32,640 candidates (p = 16).
- Per-channel metrics: entropy 7.9968–7.9977; NPCR 99.5829–99.6465%;
  UACI 33.3501–33.5454%; cross-channel isolation mean 0.3886%
  (random expectation 0.3906%); zero-repetition pool consumption
  (24,000 sampled + 51,200 row-level audit); zero-bit-error round trips
  on all eight channels.
