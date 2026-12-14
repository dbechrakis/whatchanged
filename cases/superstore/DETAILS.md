> The full technical write-up. It was the README until 2026-12-14 and moved here so the README can stay short. Nothing was removed.

# Superstore: Regional Profitability & Shipping Analytics

[![Evidence checks](https://github.com/dbechrakis/superstore-shipping-region-analysis/actions/workflows/evidence.yml/badge.svg)](https://github.com/dbechrakis/superstore-shipping-region-analysis/actions/workflows/evidence.yml)

A business intelligence case study using **Python, Power BI, DAX, and an interactive HTML dashboard** to identify regional profitability gaps and understand whether shipping or commercial factors explain performance differences.

> **The data is a demonstration dataset, not a real company.** Sample Superstore is the practice dataset distributed with Tableau. Its profit is close to a fixed function of the recorded discount: within a sub-category, the discount explains **95.6%** of the variance in line margin (discount alone 86.9%), where real transactions would leave price, cost and customer variation unexplained. So the finding that Central's gap sits in its discounted lines partly restates how the data was generated. The methods (exact decomposition, reconciliation, cohort SQL) transfer to real data. The business conclusions are an exercise.

**Result:** Central trails West by 7.02 pp of margin. Of that, −7.75 pp sits within the same products, where discounted lines (30% or more) make up 25.76% of Central's sales against 2.35% of West's. Product mix partly offsets the gap.

## Interactive portfolio demo

**[Open the live Profitability Explorer →](https://dbechrakis.github.io/superstore-shipping-region-analysis/)**

[![Superstore Profitability Explorer](docs/portfolio-overview.jpg)](https://dbechrakis.github.io/superstore-shipping-region-analysis/)

Explore year, region and category filters, margin comparisons and a downloadable regional table. The demo uses aggregates from the committed sample CSV. It contains no customer identifiers.

Run locally with `python -m http.server 8000 --directory demo`, then open `http://localhost:8000`. Source: [`demo/`](demo/).

## Executive summary

**SQL customer lifecycle case:** [inspect the six executable queries](sql/README.md) for order-grain reconciliation, window functions, monthly cohorts, equal-window 90-day repeat purchase and revenue concentration. **181 of 790 eligible customers (22.91%)** made a second purchase within 90 days. Three customers lacked a full observation window. [Source-backed SQL outputs](outputs/sql/) distinguish unobservable periods from zero activity. [Current vs historical evidence](docs/evidence-map.md).

The analysis examines sales, profit margin, dispatch performance, and product-level drivers across four US regions.

| Decision in 60 seconds | Answer |
|---|---|
| **Question** | Where should a regional profitability investigation start? |
| **Evidence** | Central's margin is **7.92%** versus West's **14.94%**. The exact product decomposition assigns **−7.747 percentage points** to lower margins within the same subcategories. Mix partly offsets the gap. |
| **Next step** | Audit recorded product economics and discount practices in Central, starting with Binders, Furnishings, Appliances and Tables. Test a proposed intervention before scaling it. |
| **Boundary** | Discounting is associated with the gap, but these observational data do not identify its causal effect or isolate logistics costs. The data is Tableau's demonstration dataset, where profit is nearly a function of discount, so the recommendation shows the method, not advice for a real retailer. |

An exact, sales-weighted product decomposition shows that category and within-category product mix slightly *offset* Central's deficit. The gap is concentrated in lower margins within the same subcategories. Average order-to-ship time is broadly similar across regions. These data do not measure delivery time or isolate logistics costs.

### What accounts for the Central-West margin gap?

| Component | Central − West (pp) |
|---|---:|
| Category mix | +0.273 |
| Subcategory mix within categories | +0.451 |
| Within-subcategory margin | **−7.747** |
| **Observed difference** | **−7.023** |

The largest negative within-product contributions are **Binders (−2.91 pp), Furnishings (−1.83 pp), Appliances (−1.71 pp), and Tables (−1.05 pp)**. Discounted lines (at least 30%) account for **25.76% of Central's realized sales versus 2.35% of West's**, but this association does not establish that discount cuts would recover the gap. Shipping-mode sales mix explains just **−0.11 pp** in a *separate, non-additive* mode-based view. Within-mode margin differs by −6.91 pp and includes commercial effects. [Read the calculation and limitations](docs/margin-driver-method.md).

### Where the gap sits across discount levels

| Discount band | Central sales share | Central margin | West sales share | West margin |
|---|---:|---:|---:|---:|
| None | 48.5% | 31.3% | 39.6% | 26.7% |
| Under 30% | 25.7% | 12.4% | 58.1% | 11.4% |
| 30% to 49% | 19.8% | −11.7% | 0% | no sales |
| 50% or more | 6.0% | −135.3% | 2.4% | −93.9% |

Central earns a *higher* margin than West on undiscounted sales. West has no sales at all in the 30% to 49% band, so there is no like-for-like West comparison for that part of Central's business. Measured as each band's contribution to the region's overall margin, Central is 4.6 pp ahead on undiscounted sales, 3.4 pp behind under 30%, 2.3 pp behind at 30% to 49% and 5.9 pp behind at 50% or more, which adds up to the −7.02 pp gap.

The gap also rests on very few lines. Removing the 10 lowest-profit lines from *each* region (0.4% of Central's lines) narrows it from −7.02 to −4.37 pp, and removing 100 per region (4.3%) leaves −0.40 pp. Nine Central lines lose $1,000 or more, against one in West.

This is accounting, not a causal estimate. A discount may reflect product, customer or negotiation patterns that also affect margin, and the missing West band means the data cannot tell what a different discount would have done. [Method and checks](docs/margin-driver-method.md).

### Business implications

- Investigate recorded product economics and discount practices in Central, starting with Binders, Furnishings, Appliances and Tables.
- Separate the size of the regional margin gap from the potential impact of any proposed intervention.
- Keep monitoring Standard Class performance, but avoid treating shipping speed as the primary root cause without stronger evidence.
- Validate commercial interventions with controlled tests before scaling them.

## Business questions

- Which regions generate revenue efficiently, and where is margin leaking?
- Does shipping-mode mix differ materially by region?
- Are order-to-ship times consistent across regions and shipping modes?
- Where are Standard Class orders dispatched after five days concentrated?
- What operational and commercial explanations are supported by the data?

## Key metrics

| Metric | Result |
|---|---:|
| Sales | **$2.30M** |
| Profit | **$286.40K** |
| Overall margin | **12.47%** |
| Central margin | **7.92%** |
| West margin | **14.94%** |
| Standard Class | Dominant shipping mode |

## Analysis approach

1. Clean and type the transactional data.
2. Build order-to-ship and profitability measures.
3. Compare sales, profit, margin, and dispatch performance by region and shipping mode.
4. Investigate product and discount patterns behind regional margin differences.
5. Translate the evidence into business recommendations while separating correlation from causation.

## Deliverables

| Artifact | Purpose |
|---|---|
| [`Superstore_Sales.pbix`](dashboard/Superstore_Sales.pbix) | Historical group Power BI dashboard and data model |
| [`power-bi-report.md`](docs/power-bi-report.md) | Page-by-page map of the PBIX visuals and measures, readable without Power BI |
| [`Superstore_Shipping_Regional_Analysis.ipynb`](notebooks/Superstore_Shipping_Regional_Analysis.ipynb) | Reproducible Python analysis |
| [`shipping_region_analysis.html`](docs/shipping_region_analysis.html) | Group HTML dashboard, figures recalculated from source and test-checked |
| [`Superstore_Sales_Report.docx`](docs/Superstore_Sales_Report.docx) | Historical group report |
| [`sql/`](sql/README.md) | Current SQL customer lifecycle and cohort case |
| [`margin-driver-method.md`](docs/margin-driver-method.md) | Reconciled Central-West decomposition, interpretation and limitations |

## Verified Python results

![Regional profit margin](outputs/regional_margin.png)

Recomputed from the committed source: **9,994 order lines, 5,009 distinct orders**, $2,297,200.86 sales and $286,397.02 profit. Standard Class orders dispatched after five days: Central **30.91%**, East **30.07%**, South **29.09%**, West **30.33%**. The denominator is distinct Standard Class orders in each region. Five days is an analytical threshold, not a contractual SLA.

[Regional CSV](outputs/regional_metrics.csv) · [Dispatch CSV](outputs/standard_dispatch_metrics.csv) · [Source hash and totals](outputs/validation.json)

The new driver evidence is independently regenerated from that same source: [summary JSON](outputs/margin_drivers.json) · [product contributions](outputs/product_margin_contributions.csv) · [discount diagnostic](outputs/discount_diagnostic.csv) · [shipping-mode contributions](outputs/shipping_mode_contributions.csv). Both product and shipping views reconcile exactly to the margin gap but **must not be summed with each other**.

## My contribution and team credit

I contributed to the original group project with Alexandros Douvlidis and Fotios Fotakis and maintain this portfolio repository. The report records team membership but does not allocate individual tasks. This repository does not claim that I individually built every dashboard page or analysis. My current portfolio edition adds the verified Python companion, an interactive profitability explorer, a reproducible margin-driver investigation and automated evidence checks. These additions make the regional and dispatch metrics inspectable while preserving the original team credit.

## Dashboard

[![Shipping and region dashboard](docs/archived-dashboard.jpg)](docs/shipping_region_analysis.html)

The group HTML dashboard above was recalculated from the committed CSV: order counts and dispatch rates use distinct orders, and margins by region and ship mode are tested against the source.

The Power BI report is structured around four analytical views ([full page and visual map](docs/power-bi-report.md)):

- **Executive Summary.** Headline KPIs and regional performance
- **Product Analysis.** Product/category profitability and margin pressure
- **Customer Analysis.** Customer and order-level patterns
- **Regional Performance.** Shipping, margin, sales, and dispatch-time analysis

The model uses a dedicated DateTable, a measures table, calculated business flags, and DAX measures for sales, profit, margin, customers, orders, AOV, and dispatch performance.

## Tools

**Power BI · DAX · Power Query · Python · pandas · NumPy · matplotlib · HTML / JavaScript**

## Context

Portfolio case study based on a group Data Visualization project at **The American College of Greece**. The team context is retained for transparency. The repository is presented as a professional analytics case study rather than as a coursework archive.

## Reproduce the current metrics

Use Python 3.12, install `requirements.txt`, and run the Python notebook from its `notebooks/` directory. The source CSV is included. Derived CSVs and charts are written to `outputs/`.

For the margin-driver investigation, run `python -m scripts.build_margin_drivers` from the repository root, followed by `python ci/verify_evidence.py` and `python -m unittest discover -s tests -v`. The new script uses only the Python standard library. Its output is a committed analytical companion to the notebook and archived dashboards, not a recalculation of those archived files.

The office documents and PBIX are **archived project deliverables**. Their embedded wording/metrics have not been refreshed. The HTML dashboard was recalculated from source on 2026-10-05 (see [VALIDATION.md](VALIDATION.md)). Otherwise the executed notebook, new driver script and exported evidence are the current reference for their respective analyses.

## Dataset

Sample Superstore, the demonstration dataset distributed with Tableau (2014 to 2017 order lines for a fictional US office-supplies retailer), as used in the original project. It is synthetic: profit follows the recorded discount so closely within each sub-category that the two together explain 95.6% of the variance in line margin (`discount_determinism` in [`margin_drivers.json`](outputs/margin_drivers.json), recomputed by CI). Treat every business finding here as a worked example of the method.

## Author

**Dimitris Bechrakis**  
Business Analyst · Commercial Analytics & Experimentation · Applied Data Science

## Licensing

See the root [MIT license](LICENSE) and [licensing scope](LICENSING.md) for covered supplemental code and separately governed team materials/data.
