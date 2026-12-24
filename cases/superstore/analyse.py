"""Why is Central's margin half of West's? The whole case, answered with ``whatchanged``.

Run from anywhere: ``python cases/superstore/analyse.py``. It rewrites ``results.json`` and the
data behind the explorer, and the tests check that both still follow from the source file.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

import whatchanged as wc

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "data" / "superstore.csv"
RESULTS = HERE / "results.json"
EXPLORER = HERE.parents[1] / "docs" / "explorer" / "data.json"

FOCUS, REFERENCE = "Central", "West"
BANDS = ("No discount", "Under 30%", "30% to 49%", "50% or more")
DIMENSIONS = ["category", "subcategory", "ship_mode", "segment", "discount_band"]


def discount_band(discount: pd.Series) -> pd.Series:
    if not discount.between(0, 1).all():
        raise ValueError("a discount is outside 0 to 1")
    edges = [discount == 0, discount < 0.30, discount < 0.50]
    return pd.Series(np.select(edges, BANDS[:3], BANDS[3]), index=discount.index)


def load(path: Path = SOURCE) -> pd.DataFrame:
    orders = pd.read_csv(path, encoding="latin1")
    orders.columns = [c.lower().replace(" ", "_").replace("-", "") for c in orders.columns]
    orders["discount_band"] = discount_band(orders["discount"])
    for column in ("order_date", "ship_date"):
        orders[column] = pd.to_datetime(orders[column], format="%m/%d/%Y")
    return orders


def split(comparison: wc.Comparison, by: list[str]) -> dict[str, float]:
    """The exact parts of the gap, in percentage points."""
    parts = comparison.decompose(by, missing="entry_exit").components
    return {
        str(name): 100 * value
        for name, value in zip(parts["component"], parts["contribution"], strict=True)
        if value != 0
    }


def products_behind(comparison: wc.Comparison, top: int = 4) -> dict[str, float]:
    """The products whose lower margin takes the most from Central, in percentage points."""
    cells = comparison.decompose(["category", "subcategory"]).cells
    rate = cells[cells["component"] == "rate"].set_index("subcategory")["contribution"]
    return {str(k): 100 * v for k, v in rate.sort_values().head(top).items()}


def bands(orders: pd.DataFrame) -> list[dict[str, Any]]:
    rows = []
    for region in (FOCUS, REFERENCE):
        part = orders[orders["region"] == region]
        for band in BANDS:
            cell = part[part["discount_band"] == band]
            sales, profit = cell["sales"].sum(), cell["profit"].sum()
            rows.append(
                {
                    "region": region,
                    "band": band,
                    "sales_share_pct": 100 * sales / part["sales"].sum(),
                    "margin_pct": 100 * profit / sales if len(cell) else None,
                }
            )
    return rows


def fixed_by_discount(orders: pd.DataFrame) -> float:
    """Share of the variance in line margin that product and discount explain together."""
    margin = orders["profit"] / orders["sales"]
    expected = margin.groupby([orders["subcategory"], orders["discount"]]).transform("mean")
    return float(1 - ((margin - expected) ** 2).sum() / ((margin - margin.mean()) ** 2).sum())


def gap_without_worst_lines(orders: pd.DataFrame, drop: int) -> float:
    margins = {}
    for region in (FOCUS, REFERENCE):
        kept = orders[orders["region"] == region].sort_values("profit", kind="stable").iloc[drop:]
        margins[region] = 100 * kept["profit"].sum() / kept["sales"].sum()
    return margins[FOCUS] - margins[REFERENCE]


def analyse(orders: pd.DataFrame) -> dict[str, Any]:
    comparison = wc.compare(
        orders, wc.Ratio("profit", "sales"), "region", REFERENCE, FOCUS, DIMENSIONS
    )
    change = comparison.change
    search = comparison.explain()
    noise = comparison.noise(unit="order_id").sampling
    one_per_order = orders.drop_duplicates("order_id")
    days = (one_per_order["ship_date"] - one_per_order["order_date"]).dt.days
    return {
        "margin_pct": {
            REFERENCE: 100 * change.baseline_value,
            FOCUS: 100 * change.current_value,
        },
        "gap_pp": 100 * change.difference,
        "by_product": split(comparison, ["category", "subcategory"]),
        "by_discount": split(comparison, ["discount_band"]),
        "by_ship_mode": split(comparison, ["ship_mode"]),
        "products_behind": products_behind(comparison),
        "bands": bands(orders),
        "search": [
            {
                "segment": row["segment"],
                "contribution_pp": 100 * row["contribution"],
                "low_pp": 100 * row["ci_low"],
                "high_pp": 100 * row["ci_high"],
                "within_noise": bool(row["within_noise"]),
            }
            for row in noise.to_dict("records")
        ],
        "search_ranks": [candidate.dimension for candidate in search.candidates],
        "days_to_ship": {
            region: float(days[one_per_order["region"] == region].mean())
            for region in (FOCUS, REFERENCE)
        },
        "variance_fixed_by_discount_and_product": fixed_by_discount(orders),
        "gap_without_ten_worst_lines_pp": gap_without_worst_lines(orders, 10),
    }


def explorer_rows(orders: pd.DataFrame) -> list[dict[str, Any]]:
    keys = ["year", "region", "category", "subcategory", "discount_band"]
    table = (
        orders.assign(year=orders["order_date"].dt.year)
        .groupby(keys)
        .agg(sales=("sales", "sum"), profit=("profit", "sum"), lines=("row_id", "size"))
        .round({"sales": 4, "profit": 4})
        .reset_index()
    )
    rows = json.loads(table.to_json(orient="records"))
    for row in rows:
        row["band"] = BANDS.index(row.pop("discount_band"))
    return rows


def main() -> None:
    orders = load()
    RESULTS.write_text(json.dumps(analyse(orders), indent=2) + "\n")
    EXPLORER.write_text(json.dumps(explorer_rows(orders), separators=(",", ":")) + "\n")


if __name__ == "__main__":
    main()
