# Superstore: Regional Profitability & Shipping Analytics

[![Evidence checks](https://github.com/dbechrakis/superstore-shipping-region-analysis/actions/workflows/evidence.yml/badge.svg)](https://github.com/dbechrakis/superstore-shipping-region-analysis/actions/workflows/evidence.yml)

**Why does the Central region earn about half the margin of the West?** A business intelligence case in Python, SQL and Power BI that splits a regional margin gap into exact, reconciled parts and tests the obvious suspect, shipping.

**[Open the live Profitability Explorer](https://dbechrakis.github.io/superstore-shipping-region-analysis/)** · [Method](docs/margin-driver-method.md) · [SQL case](sql/README.md) · [Power BI report map](docs/power-bi-report.md)

[![Superstore Profitability Explorer](docs/portfolio-overview.jpg)](https://dbechrakis.github.io/superstore-shipping-region-analysis/)

## The answer

Central's margin is **7.92%** against West's **14.94%**, a gap of **7.02 points**.

| Where the gap comes from | Central minus West (pp) |
|---|---:|
| Category mix | +0.27 |
| Product mix within categories | +0.45 |
| Lower margin on the same products | **−7.75** |
| **Total** | **−7.02** |

- **It is not the product mix.** Mix slightly helps Central. The whole gap sits in lower margins on the same products.
- **It is deep discounting.** Lines discounted 30% or more are **25.8%** of Central's sales against 2.4% of West's. On undiscounted sales Central actually earns more.
- **It is not shipping.** Shipping-mode mix explains just −0.11 points, and dispatch times are similar across regions.
- **Start the audit with four products:** Binders, Furnishings, Appliances and Tables carry most of the gap.

The SQL case adds a customer view: **22.9%** of eligible customers bought again within 90 days.

> **A note on the data.** Sample Superstore is Tableau's demonstration dataset, not a real company, and its profit follows discount almost mechanically. The methods (exact decomposition, reconciliation, cohort SQL) transfer to real data. The business conclusions are a worked example.

## Deliverables

| Artifact | What it is |
|---|---|
| [Live explorer](https://dbechrakis.github.io/superstore-shipping-region-analysis/) | Filters by year, region and category, downloadable table |
| [`sql/`](sql/README.md) | Six queries: reconciliation, window functions, cohorts, repeat purchase |
| [Margin-driver method](docs/margin-driver-method.md) | The decomposition, its checks and limits |
| [`Superstore_Sales.pbix`](dashboard/Superstore_Sales.pbix) | Power BI dashboard with DAX measures and a date table |
| [Python notebook](notebooks/Superstore_Shipping_Regional_Analysis.ipynb) | Reproducible metrics |

## Run it

```bash
python -m scripts.build_margin_drivers
python ci/verify_evidence.py
python -m unittest discover -s tests -v
```

## My part

A group Data Visualization project at The American College of Greece, with Alexandros Douvlidis and Fotios Fotakis. I added the SQL case, the Python companion, the margin decomposition, the live explorer and the automated evidence checks.

## Go deeper

[Full write-up](DETAILS.md) · [Validation](VALIDATION.md) · [Evidence map](docs/evidence-map.md)

Built by [Dimitris Bechrakis](https://github.com/dbechrakis) · MIT for code, see [LICENSING.md](LICENSING.md)
