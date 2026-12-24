"""Every number of the case follows from the source file, and agrees with a hand count."""

import csv
import json
import re
import tempfile
from collections import defaultdict
from pathlib import Path

import pandas as pd
import pytest
from analyse import (
    BANDS,
    EXPLORER,
    HERE,
    RESULTS,
    SOURCE,
    analyse,
    discount_band,
    explorer_rows,
    load,
)
from sql.run_analysis import analyze as run_sql

README = (HERE / "README.md").read_text()
FRONT = (HERE.parents[1] / "README.md").read_text()


@pytest.fixture(scope="module")
def orders():
    return load()


@pytest.fixture(scope="module")
def results(orders):
    return analyse(orders)


def same(a, b):
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(same(a[k], b[k]) for k in a)
    if isinstance(a, list):
        return len(a) == len(b) and all(same(x, y) for x, y in zip(a, b, strict=True))
    if isinstance(a, float) and isinstance(b, float):
        return a == pytest.approx(b, abs=1e-7)
    return a == b


def test_the_committed_results_follow_from_the_source(results):
    assert same(results, json.loads(RESULTS.read_text()))


def test_the_explorer_data_follows_from_the_source(orders):
    rows = explorer_rows(orders)
    assert same(rows, json.loads(EXPLORER.read_text()))
    assert sum(r["lines"] for r in rows) == len(orders) == 9994


def test_every_split_adds_up_to_the_gap(results):
    for view in ("by_product", "by_discount", "by_ship_mode"):
        assert sum(results[view].values()) == pytest.approx(results["gap_pp"], abs=1e-9)


def test_the_discount_split_matches_a_count_by_hand(results):
    """The same arithmetic without the package or pandas, from the raw file."""
    sales, profit = defaultdict(float), defaultdict(float)
    with SOURCE.open(encoding="latin1", newline="") as handle:
        for row in csv.DictReader(handle):
            d = float(row["Discount"])
            band = 0 if d == 0 else 1 if d < 0.3 else 2 if d < 0.5 else 3
            sales[row["Region"], band] += float(row["Sales"])
            profit[row["Region"], band] += float(row["Profit"])
    total = {r: sum(sales[r, b] for b in range(4)) for r in ("Central", "West")}
    mix = rate = entered = 0.0
    for b in range(4):
        share_c = sales["Central", b] / total["Central"]
        margin_c = profit["Central", b] / sales["Central", b]
        if sales["West", b] == 0:
            entered += share_c * margin_c
            continue
        share_w = sales["West", b] / total["West"]
        margin_w = profit["West", b] / sales["West", b]
        mix += (share_c - share_w) * (margin_c + margin_w) / 2
        rate += (margin_c - margin_w) * (share_c + share_w) / 2
    split = results["by_discount"]
    assert split["mix:discount_band"] == pytest.approx(100 * mix, abs=1e-9)
    assert split["rate"] == pytest.approx(100 * rate, abs=1e-9)
    assert split["entered"] == pytest.approx(100 * entered, abs=1e-9)


def pp(value):
    return f"{value:+.2f}".replace("-", "−")


def test_the_page_shows_the_numbers_of_the_analysis(results):
    product, discount, ship = (results[k] for k in ("by_product", "by_discount", "by_ship_mode"))
    deep = {
        region: sum(
            row["sales_share_pct"]
            for row in results["bands"]
            if row["region"] == region and row["band"] in BANDS[2:]
        )
        for region in ("Central", "West")
    }
    wanted = [
        f"Central earns {results['margin_pct']['Central']:.2f}% on its sales",
        f"West earns {results['margin_pct']['West']:.2f}%",
        f"adds up to {pp(results['gap_pp'])} points",
        f"| {pp(product['mix:category'] + product['mix:subcategory'])} |",
        f"| **{pp(product['rate'])}** |",
        f"| {pp(ship['mix:ship_mode'])} |",
        f"| {pp(ship['rate'])} |",
        f"| **{pp(discount['mix:discount_band'])}** |",
        f"| **{pp(discount['entered'])}** |",
        f"| {pp(discount['rate'])} |",
        f"are {deep['Central']:.1f}% of Central's sales,** against {deep['West']:.1f}% of West's",
        f"the gap is {-results['gap_without_ten_worst_lines_pp']:.2f} points",
        f"fix {results['variance_fixed_by_discount_and_product']:.1%} of the variation",
    ]
    for text in wanted:
        assert text in README, text
    names = list(results["products_behind"])
    assert f"{', '.join(names[:3])} and {names[3]}" in README
    assert f"{deep['Central']:.1f}% of Central's sales and {deep['West']:.1f}% of West's" in FRONT
    assert pp(ship["mix:ship_mode"]) in FRONT and pp(results["gap_pp"]) in FRONT


def test_the_page_is_right_about_the_search(results):
    noise = {row["segment"]: row["within_noise"] for row in results["search"]}
    assert noise == {"subcategory = Appliances": False, "subcategory = Binders": True}
    assert results["search_ranks"] == ["subcategory", "discount_band", "segment"]


def test_the_difference_at_the_same_discount_is_within_noise(orders):
    """The page calls the +0.75 noise. Resample whole orders and look."""
    import numpy as np

    counts = {}
    for region in ("Central", "West"):
        part = orders[orders["region"] == region]
        table = part.pivot_table(
            index="order_id", columns="discount_band", values=["sales", "profit"], aggfunc="sum"
        ).fillna(0)
        counts[region] = [
            table[v].reindex(columns=list(BANDS), fill_value=0).to_numpy()
            for v in ("sales", "profit")
        ]
    rng = np.random.default_rng(0)
    rates = []
    for _ in range(1000):
        share, margin = {}, {}
        for region, (sales, profit) in counts.items():
            w = np.bincount(rng.integers(0, len(sales), len(sales)), minlength=len(sales))
            s, p = (w @ sales)[[0, 1, 3]], (w @ profit)[[0, 1, 3]]
            share[region], margin[region] = s / (w @ sales).sum(), p / s
        gap = margin["Central"] - margin["West"]
        rates.append(100 * (gap * (share["Central"] + share["West"]) / 2).sum())
    low, high = np.percentile(rates, [2.5, 97.5])
    assert low < 0 < high


def test_the_edges_of_the_discount_bands():
    edges = pd.Series([0, 0.0001, 0.29, 0.30, 0.49, 0.50, 1.0])
    expected = [BANDS[i] for i in (0, 1, 1, 2, 2, 3, 3)]
    assert discount_band(edges).tolist() == expected
    for wrong in (-0.1, 1.01):
        with pytest.raises(ValueError):
            discount_band(pd.Series([wrong]))


def test_the_sql_exports_follow_from_the_source():
    committed = HERE / "sql" / "outputs"
    with tempfile.TemporaryDirectory() as folder:
        manifest = run_sql(SOURCE, Path(folder))
        for rebuilt in Path(folder).glob("*.csv"):
            assert rebuilt.read_text() == (committed / rebuilt.name).read_text(), rebuilt.name
    recorded = json.loads((committed / "manifest.json").read_text())
    for key in manifest.keys() - {"sqlite_version"}:
        assert manifest[key] == recorded[key], key
    rate = manifest["repeat_purchase_90d"]["repeat_rate_90d"]
    assert f"{rate:.1%} bought again within 90 days" in README


def test_the_links_of_the_case_exist():
    for page in (HERE / "README.md", HERE / "sql" / "README.md", HERE / "power-bi" / "README.md"):
        for link in re.findall(r"\]\(([^)#]+?)(?:#[^)]*)?\)", page.read_text()):
            if not link.startswith("http"):
                assert (page.parent / link).exists(), (page.name, link)
