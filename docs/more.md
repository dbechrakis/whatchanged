# DuckDB, method and limits

## DuckDB

`pip install "whatchanged[duckdb] @ git+https://github.com/dbechrakis/whatchanged"` lets you pass a connection and a table name. The aggregation runs in SQL and only the cells come back. Identifiers are quoted and values are passed as parameters.

```python
result = wc.compare(
    con, wc.Ratio("profit", "sales"), "month", "2026-09", "2026-10", ["region"], name="orders"
)
```

## Method

The decomposition generalises the mix and rate accounting of [`superstore-shipping-region-analysis`](https://github.com/dbechrakis/superstore-shipping-region-analysis). The search follows Bhagwan, Mahajan, Vemuri and Reddy, "Adtributor: Revenue Debugging in Advertising Systems", NSDI 2014. See [the notes on the paper](https://github.com/dbechrakis/whatchanged/blob/main/docs/adtributor-notes.md).

## Compared with other tools

`riskloc` collects several research algorithms as scripts and is not an installable library. PyRCA is a library built for causal graphs of service metrics and not for the dimensions of a business table. `whatchanged` is narrower. It works on a table, labels each answer, and publishes where it fails.

## Limits

- The exact part is accounting. It says where a difference sits and not why it arose.
- The search is a heuristic from one paper, with thresholds. The benchmark shows the scenarios where it returns the wrong segment.
- Sampling noise is checked. Seasonality, data errors and definition changes are not.
- Dimensions with thousands of elements are slow in 0.1.0 and are not benchmarked.
- The decomposition allows at most five nested levels, since the number of orders grows as a factorial.
- A sum splits into volume and value per unit only when you name a unit count with `Sum(column, units=...)`.
