# Benchmark: where it fails

The benchmark of [`docs/benchmark-plan.md`](https://github.com/dbechrakis/whatchanged/blob/main/docs/benchmark-plan.md) was fixed before it ran and was run once. Thresholds were not tuned afterwards. It uses synthetic tables with a planted change, 300 runs per cell over three shapes.

| Expectation | Result | What it found |
|---|---|---|
| B1. On one planted element at a 10% effect and low noise, `adtributor`, `adtributor_recursive` and `decompose` have F1 above 0.9 | failed | F1 of 0.95, 0.74 and 0.99. The recursive search drops to 0.22 on five dimensions of four elements, where it descends into cells that were not planted. |
| B2. On a pure mix shift, `top_delta` names a wrong element in most runs and `decompose` puts over 90% of the change on mix | passed | `top_delta` is wrong in 100% of runs. The median mix share is 101%. |
| B3. On one planted cell, one dimension at a time has recall below 0.5 and the recursive search above 0.7 | passed | Recall of 0.00 and 0.98. |
| B4. On a uniform change, `adtributor` names a segment in under 10% of runs | failed | It names one in 72.6% of runs. With noisy rows, a change that touches every cell equally still moves some elements more than others, and the search takes that for a segment. |
| B5. On two draws of the same distribution, fewer than 10% of runs keep a flagged segment after the noise check | failed | 39.2% of runs keep one. The segments are picked for being large before they are checked, so the check is applied to a selected set and its 95% interval is too narrow for that. |
| B6. At a 2% effect and high noise, no method has F1 above 0.7 | passed | The best mean F1 on any scenario is 0.23. This is the floor of what the tool can see. |

What to do with this. Treat `explain` as a pointer to look at, not a finding. Read `decompose` as accounting. When the search names a segment on a change that is small or on noisy data, run `noise()` without naming segments, so that its intervals account for the search. A false alarm on a uniform change is common, so a named segment is not proof that the change is localised.

## The noise check after a search

B5 failed because the segments were picked for being large and then tested as if they had been chosen beforehand. `noise()` now widens the intervals of segments that came out of the search, so that they hold for every element of every dimension at once. It also reports `gap_to_rest`: whether a segment changed differently from the rest of the table. A second benchmark with its own plan, [`docs/benchmark-plan-2.md`](https://github.com/dbechrakis/whatchanged/blob/main/docs/benchmark-plan-2.md), was committed before its single run on new seeds. The table above is unchanged.

| Expectation | Result | What it found |
|---|---|---|
| C1. On two draws of the same distribution, fewer than 10% of runs keep a segment | passed | 4.5% of runs, against 40.8% without the correction on the same tables. |
| C2. On a uniform change, fewer than 10% of runs keep a segment that also differs from the rest | passed | 2.8% of runs, although the search names one in 76.7%. |
| C3. On one planted element at a 10% effect and low noise, at least 90% of runs keep it and find that it differs | passed | 98.0% of runs. |

The correction has a price. At high noise the planted element is kept in 46.7% of runs instead of 55.0%, and with two planted elements in 12.7% instead of 32.0%. So "within noise" on noisy data means not settled, not that nothing happened. `gap_to_rest` looks at a segment's own ratio, so it does not see a shift in the mix: on a pure mix shift it calls a planted element different in only 11.0% of runs. Read `decompose` for that.

## The files

The full table is in `benchmarks/results.json`, and the second one in `benchmarks/search_noise.json`.
