# whatchanged

[![CI](https://github.com/dbechrakis/whatchanged/actions/workflows/ci.yml/badge.svg)](https://github.com/dbechrakis/whatchanged/actions/workflows/ci.yml)

**A number moved. Which part of the business moved it?** A Python package that compares two sides of a table, such as two months, two regions or the two arms of a test. It says where the change sits, how sure the answer is, and which kind of answer you are reading.

**[Open the example](https://dbechrakis.github.io/whatchanged/explorer/)** · [The Superstore case](cases/superstore/README.md) · [Documentation](https://dbechrakis.github.io/whatchanged/) · [Where it fails](https://dbechrakis.github.io/whatchanged/benchmark/)

```bash
pip install git+https://github.com/dbechrakis/whatchanged
```

## See it work

**Central earns 7.92% on sales, West 14.94%. Why?** The package split the gap three ways:

- **Not the products:** Central's mix is slightly better.
- **Not the shipping:** it explains −0.11 of the −7.02 points.
- **The discounts.** Discounts of 30% or more are 25.8% of Central's sales and 2.4% of West's. At the same discount level, the two earn about the same.

[![Share of sales and margin in each discount band, for the four regions](cases/superstore/discounts.png)](https://dbechrakis.github.io/whatchanged/explorer/)

[Read the case](cases/superstore/README.md), with SQL and a Power BI dashboard. The data is Tableau's demonstration dataset.

## Five-minute start

```python
import whatchanged as wc
from whatchanged.synthetic import planted

orders = planted("one_element", seed=1).table

result = wc.compare(
    orders,
    metric=wc.Ratio("profit", "sales"),
    split="side",
    baseline="a",
    current="b",
    dimensions=["d0", "d1", "d2"],
)

print(result.summary())
```

> profit/sales rose from 0.1686 to 0.1842 between a and b. In exact arithmetic, -0.001657 of the change is a shift in the mix across d0, d1, d2, 0.0153 is a change in the rate within cells, and 0.001972 is cells that entered or left. A heuristic search names d2 = v6, which account for about 104% of the change. This says where the change sits. It does not say why it happened, and sampling noise has not been checked unless you ran noise().

The table is synthetic, with a change planted in `d2 = v6`. With your own table, name its columns instead. The same from a shell:

```bash
whatchanged orders.csv --metric "profit/sales" --split month --baseline 2026-09 --current 2026-10 --by region,category,channel
```

## Three kinds of answer

Every result says which kind it is.

| Kind | Function | What it can claim |
|---|---|---|
| `exact` | `change`, `decompose` | Arithmetic. The parts add up to the change |
| `heuristic` | `explain` | A search. It can name the wrong segment |
| `statistical` | `noise` | Whether a segment stands out from sampling noise |

## Where it fails

I wrote down what the package should manage before testing it, then ran the test once. 3 of 6 expectations passed and 3 failed.

- **It finds one planted change** in one segment, when the data are not noisy.
- **It sees segments that are not there.** When everything changes equally, the search still names a segment in 72.6% of runs.
- **The fix worked.** `noise()` now accounts for the search. In a second test, planned the same way, only 2.8% of such runs keep a false segment. The price is that it misses more real changes when the data are noisy.

So treat `explain` as a place to look, and check it with `noise()`. Every number is in the [benchmark](https://dbechrakis.github.io/whatchanged/benchmark/).

## Limits

- **It says where, not why.**
- **It checks sampling noise only,** not seasonality, data errors or changed definitions.
- **Dimensions with thousands of values are slow** and not benchmarked.

**Go deeper:** [The three kinds of answer](docs/answers.md) · [Second case, flights](docs/flights.md) · [Reference](https://dbechrakis.github.io/whatchanged/api/) · [Working from DuckDB](docs/more.md#duckdb) · [Method and other tools](docs/more.md#method) · [Changelog](CHANGELOG.md)

Built by [Dimitris Bechrakis](https://github.com/dbechrakis) · MIT License, except the [Superstore data and dashboard](cases/superstore/README.md#credit-and-rights)
