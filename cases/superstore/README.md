# Superstore: why does one region earn half the margin of another?

**Central earns 7.92% on its sales. West earns 14.94%.** This case takes that 7.02-point gap apart with [`whatchanged`](../../README.md), in SQL, Python and Power BI.

**[Open the explorer](https://dbechrakis.github.io/whatchanged/explorer/)** · [The code](analyse.py) · [SQL](sql/README.md) · [Power BI](power-bi/README.md)

[![Share of sales and margin in each discount band, for the four regions](discounts.png)](https://dbechrakis.github.io/whatchanged/explorer/)

## The answer: how deep it discounts, not what it sells

The same gap, asked in three ways. Each split adds up to −7.02 points, apart from rounding.

| Is it... | What the split says | Points |
|---|---|---:|
| **the products?** | Central sells a slightly better mix | +0.72 |
| | It earns less on the same products | **−7.75** |
| **the shipping?** | A different mix of shipping modes | −0.11 |
| | It earns less within the same mode | −6.91 |
| **the discounts?** | More of its sales are at deeper discounts | **−5.45** |
| | It sells at 30% to 49% off, which West never does | **−2.31** |
| | The margin at the same discount level | +0.75 |

- **At the same discount level, the two regions earn about the same.** The +0.75 is small and within noise.
- **Discounts of 30% or more are 25.8% of Central's sales,** against 2.4% of West's.
- **Where to look first:** Binders, Furnishings, Appliances and Tables.
- **It rests on few lines.** Without the ten worst lines of each region, the gap is 4.37 points.

## Where the search fell short

The automatic search put two products first, Appliances and Binders, and the discount second. Checked for noise, only Appliances holds: Binders could be chance. So the search gave a place to look, and the discount answer came from asking about it directly.

> **The data is Tableau's demonstration dataset, not a real company.** Product and discount fix 95.6% of the variation in margin, almost by formula. So the method carries over to real data, and the conclusion is a worked example.

## What is inside

| Part | What it is |
|---|---|
| [`analyse.py`](analyse.py) | The whole analysis, about 150 lines. Writes [`results.json`](results.json) |
| [Explorer](https://dbechrakis.github.io/whatchanged/explorer/) | Filters by year, region and category |
| [`sql/`](sql/README.md) | Six queries on customers: 22.9% bought again within 90 days |
| [`power-bi/`](power-bi/README.md) | The original dashboard, with DAX measures and a date table |

## Run it

```bash
pip install -e ".[dev]"
python cases/superstore/analyse.py
python -m pytest cases/superstore
```

The tests check the numbers on this page against the source file.

## Credit and rights

The Power BI dashboard is group work from a Data Visualization course at The American College of Greece, with Alexandros Douvlidis and Fotios Fotakis. I added the analysis, the SQL and the explorer later.

The MIT License covers the code. It does not cover the dataset or the group's dashboard. This study had [its own repository](https://github.com/dbechrakis/superstore-shipping-region-analysis), which keeps the group report and the earlier versions.
