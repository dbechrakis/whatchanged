# Second benchmark: the noise check after a search

Written and committed before the run. The first benchmark (`benchmark-plan.md`) and its results stay as they are.

**Why.** Expectation B5 of the first benchmark failed: on two draws of the same distribution, 39.2% of runs kept a segment after the noise check. The search picks segments for being large, and the check then treated them as if they had been chosen beforehand. B4 failed too: on a change that touches every element equally, the search names a segment in 72.6% of runs.

**What changed.**

- `noise()` without `segments` now gives intervals that hold for every element of every dimension at once. The half width is the 95% quantile of the largest standardised deviation over all those elements in the bootstrap.
- `gap_to_rest` compares a segment's current value with the value it would have had by changing in the same proportion as the rest of the table. Its intervals are built in the same way.

The search itself and its thresholds are untouched. The code was tried on seeds 90000 to 92011 while it was written. Those seeds are not used here.

## Expectations

- C1. On `null`, fewer than 10% of runs keep a segment, meaning that at least one named segment has a corrected interval for its contribution that excludes zero.
- C2. On `uniform`, pooled over effect and noise, fewer than 10% of runs keep a segment that also differs from the rest, meaning that the interval of `gap_to_rest` excludes zero too.
- C3. On `one_element` at the 10% effect and low noise, at least 90% of runs keep the planted element and find that it differs from the rest.

The correction has a price, reported next to these without a threshold: how often the planted element is kept at high noise, before and after the correction. On `mix_shift` no element changes its own ratio, so `gap_to_rest` is expected to say that the elements move with the rest. That share is reported as well.

## Details

- Seeds are `200000 + 1000 * s + i` for shape `s`, with `i` from 0 to 99. The shapes, rows, 200 resamples, 95% level and default thresholds are those of the first benchmark.
- The segments are those that `explain` names. A run in which it names nothing keeps none.
- "Before" is the same check on the same segments with `searched=False`.
- The run is made once with `benchmarks/run_search_noise.py`. A failed expectation is reported as failed.
