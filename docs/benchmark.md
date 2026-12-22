# Benchmark

The plan was fixed before the first run and the run was made once. The tables are synthetic, with a planted change, and there are 300 runs per cell over three shapes. Thresholds were not tuned afterwards.

| Expectation | Result |
|---|---|
| B1 | failed |
| B2 | passed |
| B3 | passed |
| B4 | failed |
| B5 | failed |
| B6 | passed |

A second benchmark covers the correction that followed the failure of B5. Its plan was committed before its single run on new seeds. C1, C2 and C3 passed. The results above were not changed.

The README has the numbers and what each failure means. The full table is in `benchmarks/results.json`, and the second one in `benchmarks/search_noise.json`.
