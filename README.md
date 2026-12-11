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


## Datasets and how to regenerate them

All archived datasets below are experimental outputs; NIST SP 800-22
evaluation data are not distributed (only the generating code is provided).

| Dataset path | Generating program | How to regenerate |
|---|---|---|
| `data/sboxes/sboxes_25351_16bit.{npy,mat}` | `matlab/run_sbox_full_enumeration_par.m` (or `.m`) | run in MATLAB; writes a new RunStore directory under `matlab_experiments/results/` |
| `data/sboxes/sample_sbox_16bit.csv` | `matlab/compute_fullpool_metrics.m` / pool index | extract row 4188 (1-based) of `sboxes_25351_16bit.mat` |
| `data/ensemble/fullpool_25351_metrics.csv` | `matlab/compute_fullpool_metrics.m` | run with no args (25,351 rows); `compute_fullpool_metrics(50)` for quick mode |
| `data/ensemble/per_sbox_coordinate_nl.csv`, `per_sbox_sac_mean.csv` | `matlab/run_sbox_batch.m` + `+chaos/+sbox/evaluateSbox.m` | batch of 1,000 S-Boxes (keep=1000) |
| `data/dynamics/le_qr_spectrum.{csv,mat}` | `matlab/figure_reproduction/reproduce_le_qr.m` | QR/Benettin spectrum over `r in (0,1)` |
| `data/dynamics/lyp_wolf2_wolf_spectrum.csv` | `matlab/figure_reproduction/wolf_le/lyapunov_wolf.m` + `extract_fig_data.m` | Wolf largest-LE per channel; archived `.fig` data extracted via `extract_fig_data` |
| `data/scale_index/*.csv` | `matlab/figure_reproduction/rerun_scale_index.m` (+ `scale_index/haar_scaleindex.m`) | Haar scale index over p=4:2:64 |
| `data/sad/{anti_diff_sad.txt,sad_values.csv}` | `matlab/figure_reproduction/rerun_sad.m` (+ `difference_distribution/sad/`) | SAD under +/-2^-8 and +/-2^-16 perturbations |
| `data/distributions/at_diff_16bit_255d.csv` | `matlab/figure_reproduction/rerun_at_diff.m` | 16-bit difference distributions over 9 r values |
| `data/distributions/probability_density_xn_plcm_4panels.csv` | `matlab/figure_reproduction/eps_extract_plcm.py` | 4-panel PLCM density from the archived EPS |
| `data/distributions/*fe_*.csv` | `matlab/figure_reproduction/rerun_fuzzy_entropy.m` (+ `fuzzy_entropy/Fuzz_En.m`) | FuzzyEn over p=4:2:64 for four digital maps |
| `data/distributions/{kl_divergence.csv,density_kl.mat}` | `matlab/figure_reproduction/statistical_validation.m` | x-marginal density matrix + KL divergence vs uniform |
| `data/wdm/*.csv`, `data/wdm/*.json` | `src/wdm/e1_reversibility.py`, `e2_isolation.py`, `e3_metrics.py`, `e4_sbox_pool.py` | run the four scripts in order (`python3 src/wdm/e*.py`) |
| `data/enumeration/*` | `matlab/run_sbox_full_enumeration_par.m` (W=1,2,4,6,8) | single-session sweep; summary written to `data/enumeration/` |
| `data/performance/comparison_table.csv` | literature values transcribed from cited works | Proposed row uses `+chaos/+sbox/evaluateSbox.m` |

Smoke test for all MATLAB generators (runs in <1 min):
`matlab -batch "addpath('tests'); test_matlab_generators"`.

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
- Per-channel metrics: entropy 7.9969–7.9974; NPCR 99.4843–99.6653%;
  UACI 33.1039–33.6046%; cross-channel isolation mean 0.3902%
  (random expectation 0.3906%); zero-repetition pool consumption
  (24,000 sampled + 51,200 row-level audit); zero-bit-error round trips
  on all eight channels.
