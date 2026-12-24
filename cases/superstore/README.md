# Superstore Profitability

[![Evidence checks](https://github.com/dbechrakis/superstore-shipping-region-analysis/actions/workflows/evidence.yml/badge.svg)](https://github.com/dbechrakis/superstore-shipping-region-analysis/actions/workflows/evidence.yml)

**Why does the Central region earn about half the margin of the West?** A business case in SQL, Python and Power BI that splits the gap into parts that add up exactly, and tests the obvious suspect, shipping.

**[Open the live Profitability Explorer](https://dbechrakis.github.io/superstore-shipping-region-analysis/)** · [SQL case](sql/README.md) · [Power BI](docs/power-bi-report.md) · [Method](docs/margin-driver-method.md)

[![The Profitability Explorer: sales, profit and margin with filters for year, region and category](docs/page.png)](https://dbechrakis.github.io/superstore-shipping-region-analysis/)

## The answer

Central's margin is **7.92%** against West's **14.94%**, a gap of **7.02 points**.

| Where the gap comes from | Central minus West (pp) |
|---|---:|
| Category mix | +0.27 |
| Product mix within categories | +0.45 |
| Lower margin on the same products | **−7.75** |
| **Total** | **−7.02** |

- **It is deep discounting.** Lines discounted 30% or more are **25.8%** of Central's sales against 2.4% of West's. On undiscounted sales Central earns more.
- **It is not the product mix.** Mix slightly helps Central.
- **It is not shipping.** It explains just −0.11 points, and dispatch times are similar.
- **Where to start:** Binders, Furnishings, Appliances and Tables carry most of the gap.

> **A note on the data.** This is Tableau's demonstration dataset, not a real company, and its profit follows discount almost mechanically. The method transfers to real data. The conclusions are a worked example.

## What is inside

| Part | What it is |
|---|---|
| [Live explorer](https://dbechrakis.github.io/superstore-shipping-region-analysis/) | Filters by year, region and category, downloadable table |
| [SQL case](sql/README.md) | Six queries: reconciliation, window functions, cohorts, and repeat purchase (22.9% bought again within 90 days) |
| [Margin-driver method](docs/margin-driver-method.md) | The decomposition, its checks and limits |
| [Power BI dashboard](dashboard/Superstore_Sales.pbix) | DAX measures and a date table, with a [map of the report](docs/power-bi-report.md) |
| [Python notebook](notebooks/Superstore_Shipping_Regional_Analysis.ipynb) | Reproducible metrics |

## Run it

```bash
python -m scripts.build_margin_drivers
python ci/verify_evidence.py
python -m unittest discover -s tests -v
```

## My part

A group Data Visualization project at The American College of Greece, with Alexandros Douvlidis and Fotios Fotakis. I added the SQL case, the Python companion, the margin decomposition, the live explorer and the automated evidence checks.

**Go deeper:** [Full write-up](DETAILS.md) · [Validation](VALIDATION.md) · [Evidence map](docs/evidence-map.md)

Built by [Dimitris Bechrakis](https://github.com/dbechrakis) · MIT for code, see [LICENSING.md](LICENSING.md)
