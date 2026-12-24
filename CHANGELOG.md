# Changelog

## Unreleased (0.1.0)

- Metrics: `Sum`, `Ratio`, `Mean`.
- `decompose`: an exact mix and rate decomposition by Shapley allocation. It reproduces the published Superstore margin gap to three decimals.
- `explain`: Adtributor from the paper, single and recursive, with the answer that no segment explains the change.
- `noise`: a bootstrap over units and a rank among earlier period pairs.
- `noise` corrects its intervals for the search when it checks the segments that `explain` named, and `gap_to_rest` tells a segment that changed on its own from one that moved with the rest. A second benchmark, planned before its run, measures both.
- A DuckDB path that aggregates in SQL, and a command line.
- A benchmark, fixed before it was run and run once. Three expectations failed, and each is in the README.
- A second worked case on US flight data of the Bureau of Transportation Statistics, May and June 2024, with its aggregated fixture.
- The Superstore study moved in from its own repository, with its history. It now runs on this package, and adds the split by discount, an explorer, a SQL case and a Power BI dashboard.
- `Sum(column, units=...)` lets `decompose` split a change in a sum into volume and value per unit.
- Cut from this version, in the order the plan allowed: the external benchmark on `riskloc` datasets, whose semi-synthetic data live in another repository and could not be fetched.
- Not yet done: the release to PyPI. It needs the owner's accounts and the tag `v0.1.0`.
