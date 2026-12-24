import importlib.util
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from whatchanged import Ratio, Segment, Sum, compare
from whatchanged.synthetic import planted

ROOT = Path(__file__).resolve().parent.parent
RESULTS = json.loads((ROOT / "benchmarks" / "search_noise.json").read_text())


def comparison(scenario, seed=1, **kw):
    p = planted(scenario, seed=seed, **kw)
    return p, compare(p.table, p.metric, p.split, p.baseline, p.current, p.dimensions)


def test_segments_from_the_search_get_wider_intervals_than_segments_chosen_beforehand():
    _, c = comparison("one_element", rows=20000)
    segments = list(c.explain().segments)
    beforehand = c.noise(unit="unit", segments=segments, n_boot=200).sampling
    default = c.noise(unit="unit", n_boot=200)
    asked = c.noise(unit="unit", segments=segments, n_boot=200, searched=True).sampling
    width = default.sampling["ci_high"] - default.sampling["ci_low"]
    assert (width > 1.2 * (beforehand["ci_high"] - beforehand["ci_low"])).all()
    pd.testing.assert_frame_equal(default.sampling, asked)
    assert default.parameters["searched"] == ["d0", "d1", "d2"]
    assert not default.sampling["within_noise"].any()
    assert not default.sampling["moves_with_rest"].any()


def test_passing_segments_keeps_the_uncorrected_interval():
    _, c = comparison("null", rows=4000)
    segments = [Segment((("d0", "v1"),), 0.0, 0.0)]
    check = c.noise(unit="unit", segments=segments, n_boot=100)
    assert check.parameters["searched"] is None
    row = check.sampling.iloc[0]
    assert row["within_noise"] == (row["ci_low"] <= 0.0 <= row["ci_high"])


def test_the_gap_to_the_rest_matches_a_hand_calculation():
    n = 20
    rng = np.random.default_rng(0)
    rows = []
    for side, west, east in (("a", 0.2, 0.4), ("b", 0.2, 0.2)):
        for region, rate in (("west", west), ("east", east)):
            noise = rng.normal(0, 0.01, n)
            noise -= noise.mean()
            rows += [(side, region, 1.0, rate + e) for e in noise]
    df = pd.DataFrame(rows, columns=["side", "region", "sales", "profit"])
    west = [Segment((("region", "west"),), 0.0, 0.0)]
    ratio = compare(df, Ratio("profit", "sales"), "side", "a", "b", ["region"])
    row = ratio.noise(segments=west, n_boot=100).sampling.iloc[0]
    # The rest halved, so west would have gone from 0.2 to 0.1. It stayed at 0.2.
    assert row["gap_to_rest"] == pytest.approx(0.1)
    assert row["moves_with_rest"] is False or not row["moves_with_rest"]
    total = compare(df, Sum("profit"), "side", "a", "b", ["region"])
    row = total.noise(segments=west, n_boot=100).sampling.iloc[0]
    assert row["gap_to_rest"] == pytest.approx(n * 0.2 - n * 0.2 * 0.5)


def test_a_tiny_or_unknown_segment_has_no_gap():
    _, c = comparison("null", rows=4000)
    c.table.loc[c.table.index[:3], "d0"] = "tiny"
    segments = [Segment((("d0", "tiny"),), 0.0, 0.0), Segment((("d0", "nope"),), 0.0, 0.0)]
    rows = c.noise(unit="unit", segments=segments, n_boot=50, searched=True).sampling
    assert rows["gap_to_rest"].isna().all()
    assert all(value is None for value in rows["moves_with_rest"])


def test_rows_without_a_unit_are_left_out():
    p, c = comparison("null", rows=4000)
    full = p.table.copy()
    p.table["unit"] = p.table["unit"].astype(object)
    p.table.loc[p.table.index[::7], "unit"] = None
    kept = full.loc[p.table["unit"].notna()]
    segments = [Segment((("d0", "v1"),), 0.0, 0.0)]
    without = compare(kept, p.metric, p.split, p.baseline, p.current, p.dimensions)
    columns = ["gap_to_rest", "gap_low", "gap_high"]
    a = c.noise(unit="unit", segments=segments, n_boot=50, searched=True).sampling[columns]
    b = without.noise(unit="unit", segments=segments, n_boot=50, searched=True).sampling[columns]
    pd.testing.assert_frame_equal(a, b)


def test_the_result_is_valid_json_without_nan():
    _, c = comparison("null", rows=4000)
    check = c.noise(segments=[Segment((("d0", "nope"),), 0.0, 0.0)], n_boot=20)
    out = json.loads(json.dumps(check.to_dict(), allow_nan=False))
    assert out["sampling"][0]["gap_to_rest"] is None


def test_a_reduced_rerun_agrees_with_the_committed_results():
    path = ROOT / "benchmarks" / "run_search_noise.py"
    spec = importlib.util.spec_from_file_location("bench_search", path)
    bench = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bench)
    null = [bench.one_run(("null", 0.10, "high", 0, i)) for i in range(25)]
    assert np.mean([r["kept"] for r in null]) <= 0.2
    clear = [bench.one_run(("one_element", 0.10, "low", 0, i)) for i in range(8)]
    assert np.mean([r["planted_kept_and_differs"] for r in clear]) >= 0.8


def test_the_readme_reports_the_results_file():
    page = (ROOT / "docs" / "benchmark.md").read_text()
    table = pd.DataFrame(RESULTS["table"])
    means = table.groupby("scenario")[["named", "kept_before", "kept"]].mean()
    high = table[(table["scenario"] == "one_element") & (table["noise"] == "high")].iloc[0]
    e = RESULTS["expectations"]
    wanted = [
        f"{e['C1']['value']:.1%} of runs, against {means.loc['null', 'kept_before']:.1%}",
        f"{e['C2']['value']:.1%} of runs, although the search names one in "
        f"{means.loc['uniform', 'named']:.1%}",
        f"{e['C3']['value']:.1%} of runs.",
        f"in {high['planted_kept']:.1%} of runs instead of {high['planted_before']:.1%}",
    ]
    for text in wanted:
        assert text in page, text
    for name, item in e.items():
        row = next(line for line in page.splitlines() if line.startswith(f"| {name}."))
        assert ("passed" if item["passed"] else "failed") in row
    assert RESULTS["seeds"] == 100 and set(table["runs"]) == {300}
