# A worked case: why is Central's margin lower than West's

The first table is the Sample Superstore extract, aggregated to region, category and subcategory. The question is why the profit margin of Central is lower than West's. The answers below describe where the gap sits.

```python
import pandas as pd
import whatchanged as wc

cells = pd.read_csv("tests/data/superstore_cells.csv")
pair = cells[cells["region"].isin(["West", "Central"])]
result = wc.compare(
    pair, wc.Ratio("profit", "sales"), "region", "West", "Central", ["category", "subcategory"]
)
parts = result.decompose(["category", "subcategory"]).components
print((parts.set_index("component")["contribution"] * 100).round(3))
```

The gap is -7.023 percentage points. Category mix contributes +0.273 and subcategory mix +0.451. The rate within each subcategory contributes -7.747. The parts add up to the gap.

In words: Central sells a slightly better mix of products than West, and earns a much lower margin on the same products. That is where the gap sits. It does not say why Central's margins are lower.

## The same gap, by discount

The orders carry one more column that could matter: the discount. This time the table is the raw order lines, and the dimension is the discount in four bands.

```python
lines = pd.read_csv("cases/superstore/data/superstore.csv", encoding="latin1")
lines["band"] = pd.cut(
    lines["Discount"], [-1, 0, 0.299, 0.499, 1], labels=["none", "<30%", "30-49%", "50%+"]
).astype(str)
result = wc.compare(lines, wc.Ratio("Profit", "Sales"), "Region", "West", "Central", ["band"])
parts = result.decompose(missing="entry_exit").components
print((parts.set_index("component")["contribution"] * 100).round(3))
```

The mix of discount bands contributes -5.454. The band from 30% to 49%, in which West has no sales at all, contributes -2.314 as an entered cell. The rate within a band contributes +0.745, which is small. So Central gives deeper discounts more often, and at the same discount it earns about what West earns.

The product split and the discount split are two views of one gap. Do not add them together. The data is Tableau's demonstration dataset, in which product and discount fix 95.6% of the variation in line margin, so the conclusion is a worked example and not a finding about a real company.

**[Filter the same data in the explorer](explorer/index.html)** · [The full case, with SQL and Power BI](https://github.com/dbechrakis/whatchanged/tree/main/cases/superstore)

[A second case](flights.md) uses public flight data.
