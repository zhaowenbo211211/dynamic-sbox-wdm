# MATLAB component

- MATLAB R2024a (24.1) used for all recorded runs; any R2020b+ should work
  (the +chaos package avoids toolboxes; the parallel driver needs the
  Parallel Computing Toolbox).
- Parallel enumeration (`run_sbox_full_enumeration_par.m`): the local
  cluster profile `NumWorkers` must allow W=8 (default = physical core
  count). Raise it once with `c = parcluster('local'); c.NumWorkers = 8;
  c.saveProfile;` before running W>core-count configurations.
- `run_sbox_full_enumeration.m` is the serial driver (no pool).
- `run_nist_input.m` regenerates the NIST SP 800-22 evaluation bit-stream
  inputs for the 16-bit PRNG (100 sequences x 1e6 bits). The NIST STS
  evaluation itself is an external interactive step; the evaluation data
  files are not distributed with this package (only the generating code).
