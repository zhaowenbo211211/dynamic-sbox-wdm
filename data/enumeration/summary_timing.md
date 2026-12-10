#  machine summary (script-generated)

same-session W1 median denominator: 8782.5 s

| W | n | min (s) | median (s) | spread (s) | speedup | efficiency | legacy (s) | dev vs legacy (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 8782.5 | 8782.5 | 0.0 | 1.00 | 1.00 | 9427.4 | -6.8 |
| 2 | 1 | 4479.3 | 4479.3 | 0.0 | 1.96 | 0.98 | 4493.9 | -0.3 |
| 4 | 2 | 2261.8 | 2265.2 | 6.8 | 3.88 | 0.97 | 2227.4 | +1.7 |
| 6 | 2 | 1505.7 | 1507.9 | 4.6 | 5.82 | 0.97 | 2603.6 | -42.1 |
| 8 | 2 | 1519.8 | 1530.3 | 20.9 | 5.74 | 0.72 | 2286.8 | -33.1 |

## Verdicts (verbatim rules)

- D1 monotonicity: t4=2265.2 t6=1507.9 t8=1530.3 -> W6 not slower than W8 -> systematic
- D2 order: R1 sign -1, R2 sign -1 -> same sign -> order-independent (systematic)
- D3 denominator: same-session W1=8782.5s vs 9427.4 -> 6.84% -> DENOMINATOR FAILED (>3%) - table values pending author adjudication
- D4 load: runs with post-poll load1 >= 0.5: 0 (see run records)
