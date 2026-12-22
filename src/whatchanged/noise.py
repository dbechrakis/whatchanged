"""Statistical checks on the segments that a comparison names: sampling noise and usual range."""

from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations
from typing import Any

import numpy as np
import numpy.typing as npt
import pandas as pd

from whatchanged.errors import WhatChangedError
from whatchanged.metrics import Metric, Sum
from whatchanged.result import NoiseCheck, Segment

BOOTSTRAP_CHUNK = 200
MIN_UNITS = 10  # a segment with fewer units on a side is too small to compare with the rest


def _mask(df: pd.DataFrame, conditions: tuple[tuple[str, Any], ...]) -> pd.Series:
    mask = pd.Series(True, index=df.index)
    for column, value in conditions:
        mask &= df[column] == value
    return mask


def _parts(df: pd.DataFrame, metric: Metric) -> tuple[npt.NDArray[Any], npt.NDArray[Any]]:
    num = df[metric.numerator].to_numpy(dtype=float)
    if isinstance(metric, Sum):
        return num, np.zeros(len(df))
    if metric.denominator is None:
        return num, np.ones(len(df))
    return num, df[metric.denominator].to_numpy(dtype=float)


def contribution(
    metric: Metric,
    n0: Any,
    d0: Any,
    n1: Any,
    d1: Any,
    n0_seg: Any,
    d0_seg: Any,
    n1_seg: Any,
    d1_seg: Any,
) -> Any:
    """The change in the metric when only the segment moves from baseline to current values."""
    if metric.additive:
        return n1_seg - n0_seg
    return (n0 - n0_seg + n1_seg) / (d0 - d0_seg + d1_seg) - n0 / d0


def segment_contribution(
    df: pd.DataFrame,
    metric: Metric,
    split: str,
    baseline: Any,
    current: Any,
    conditions: tuple[tuple[str, Any], ...],
) -> float | None:
    """The contribution of a segment for one pair of sides, or None when it cannot be computed."""
    sides = []
    for value in (baseline, current):
        rows = df[df[split] == value]
        if rows.empty:
            return None
        num, den = _parts(rows, metric)
        mask = _mask(rows, conditions).to_numpy()
        sides.append((num.sum(), den.sum(), num[mask].sum(), den[mask].sum()))
    (n0, d0, n0s, d0s), (n1, d1, n1s, d1s) = sides
    if not metric.additive and (d0 <= 0 or d1 <= 0 or d0 - d0s + d1s <= 0):
        return None
    return float(contribution(metric, n0, d0, n1, d1, n0s, d0s, n1s, d1s))


def _unit_matrix(
    rows: pd.DataFrame, metric: Metric, unit: str | None, segments: list[Segment]
) -> npt.NDArray[Any]:
    num, den = _parts(rows, metric)
    columns = [num, den]
    for seg in segments:
        mask = _mask(rows, seg.conditions).to_numpy()
        columns.extend([np.where(mask, num, 0.0), np.where(mask, den, 0.0)])
    frame = pd.DataFrame(np.column_stack(columns))
    if unit is None:
        return frame.to_numpy()
    return frame.groupby(pd.Index(rows[unit].to_numpy()), sort=False).sum().to_numpy()


def _bootstrap_sums(
    matrix: npt.NDArray[Any], n_boot: int, rng: np.random.Generator
) -> npt.NDArray[Any]:
    n_units = matrix.shape[0]
    out = np.empty((n_boot, matrix.shape[1]))
    done = 0
    probabilities = np.full(n_units, 1.0 / n_units)
    while done < n_boot:
        size = min(BOOTSTRAP_CHUNK, n_boot - done)
        counts = rng.multinomial(n_units, probabilities, size=size)
        out[done : done + size] = counts @ matrix
        done += size
    return out


@dataclass(frozen=True)
class _Family:
    """Every element that a search could have named, with bootstrap draws of its statistics."""

    index: dict[tuple[tuple[str, Any], ...], int]
    contribution: npt.NDArray[Any]
    contribution_draws: npt.NDArray[Any]
    gap: npt.NDArray[Any]
    gap_draws: npt.NDArray[Any]


def _gap(metric: Metric, n0: Any, d0: Any, n1: Any, d1: Any, sums: list[Any]) -> Any:
    """The segment's current value minus the value it would have had by changing like the rest."""
    n0s, d0s, n1s, d1s = sums
    with np.errstate(divide="ignore", invalid="ignore"):
        if metric.additive:
            return n1s - n0s * (n1 - n1s) / (n0 - n0s)
        growth = ((n1 - n1s) / (d1 - d1s)) / ((n0 - n0s) / (d0 - d0s))
        return n1s / d1s - n0s / d0s * growth


def _family(
    df: pd.DataFrame,
    metric: Metric,
    split: str,
    sides: tuple[Any, Any],
    groups: list[tuple[str, ...]],
    unit: str | None,
    n_boot: int,
    rng: np.random.Generator,
) -> _Family:
    """Bootstrap every combination of values of the dimensions in ``groups`` at once."""
    inside = df[split].isin(sides)
    if unit is not None:
        inside &= df[unit].notna()  # a row without a unit cannot be resampled
    rows = df[inside].reset_index(drop=True)
    index: dict[tuple[tuple[str, Any], ...], int] = {}
    codes = []
    for group in groups:
        code = rows.groupby(list(group), observed=True, sort=False).ngroup().to_numpy()
        firsts = pd.Series(np.arange(len(rows)))[code >= 0].groupby(code[code >= 0]).first()
        offset = len(index)
        for values in rows.loc[firsts.to_numpy(), list(group)].itertuples(index=False, name=None):
            index[tuple(sorted(zip(group, values, strict=True), key=lambda c: c[0]))] = len(index)
        codes.append(np.where(code >= 0, code + offset, -1))
    size = len(index)
    points: list[Any] = []
    draws: list[Any] = []
    enough = np.ones(size, dtype=bool)
    for value in sides:
        here = (rows[split] == value).to_numpy()
        num, den = _parts(rows[here], metric)
        units = np.arange(here.sum()) if unit is None else pd.factorize(rows.loc[here, unit])[0]
        n_units = int(units.max()) + 1
        element = np.concatenate([c[here] for c in codes])
        keep = element >= 0
        owner = np.tile(units, len(codes))[keep]
        element = element[keep]
        num_long, den_long = np.tile(num, len(codes))[keep], np.tile(den, len(codes))[keep]
        pairs = np.unique(owner.astype(np.int64) * size + element)
        enough &= np.bincount(pairs % size, minlength=size) >= MIN_UNITS
        totals = np.empty((n_boot + 1, 2))
        parts = np.empty((n_boot + 1, 2, size))
        probabilities = np.full(n_units, 1.0 / n_units)
        count: npt.NDArray[Any]
        for b in range(n_boot + 1):
            if b == 0:  # the first row is the data itself
                count = np.ones(n_units)
            else:
                count = rng.multinomial(n_units, probabilities).astype(float)
            weight, weight_long = count[units], count[owner]
            totals[b] = weight @ num, weight @ den
            parts[b, 0] = np.bincount(element, weight_long * num_long, minlength=size)
            parts[b, 1] = np.bincount(element, weight_long * den_long, minlength=size)
        points.append(totals)
        draws.append(parts)
    n0, d0 = points[0][:, :1], points[0][:, 1:]
    n1, d1 = points[1][:, :1], points[1][:, 1:]
    sums = [draws[0][:, 0], draws[0][:, 1], draws[1][:, 0], draws[1][:, 1]]
    moved = np.asarray(contribution(metric, n0, d0, n1, d1, *sums), dtype=float)
    gap = np.asarray(_gap(metric, n0, d0, n1, d1, sums), dtype=float)
    gap[:, ~enough] = np.nan
    return _Family(index, moved[0], moved[1:], gap[0], gap[1:])


def _bands(
    point: npt.NDArray[Any], draws: npt.NDArray[Any], level: float, over: npt.NDArray[Any]
) -> tuple[npt.NDArray[Any], npt.NDArray[Any]]:
    """Intervals that hold together, at the given level, for every element in ``over``.

    The half width is a quantile of the largest standardised deviation over those elements."""
    usable = np.isfinite(point) & np.isfinite(draws).all(axis=0)
    spread = np.full(len(point), np.nan)
    spread[usable] = draws[:, usable].std(axis=0)
    usable &= spread > 0
    counted = usable & over
    if not counted.any():
        return np.full(len(point), np.nan), np.full(len(point), np.nan)
    largest = (np.abs(draws[:, counted] - point[counted]) / spread[counted]).max(axis=1)
    width = float(np.quantile(largest, level)) * spread
    return np.where(usable, point - width, np.nan), np.where(usable, point + width, np.nan)


def _history_frame(
    df: pd.DataFrame,
    metric: Metric,
    split: str,
    segments: list[Segment],
    current_values: dict[str, float],
    history: list[tuple[Any, Any]],
) -> pd.DataFrame:
    rows = []
    for seg in segments:
        past = [
            c
            for pair in history
            if (c := segment_contribution(df, metric, split, pair[0], pair[1], seg.conditions))
            is not None
        ]
        current = current_values[seg.label()]
        if past:
            absolute = np.abs(np.array(past))
            rank = float(np.mean(absolute <= abs(current)))
            larger = bool(abs(current) > absolute.max())
        else:
            rank, larger = float("nan"), False
        rows.append(
            {
                "segment": seg.label(),
                "history_pairs": len(past),
                "rank_in_history": rank,
                "larger_than_all_history": larger,
            }
        )
    return pd.DataFrame(rows)


def noise_check(
    df: pd.DataFrame,
    metric: Metric,
    split: str,
    baseline: Any,
    current: Any,
    segments: list[Segment],
    unit: str | None = None,
    n_boot: int = 1000,
    level: float = 0.95,
    seed: int = 0,
    history: list[tuple[Any, Any]] | None = None,
    searched: tuple[str, ...] | None = None,
) -> NoiseCheck:
    """Resample units within each side and give each segment's contribution an interval.

    A segment whose interval contains zero is flagged as within sampling noise. ``searched`` names
    the dimensions that a search went through to pick the segments. A segment picked for being
    large looks significant too often, so the intervals then hold for every element of those
    dimensions at once.

    ``gap_to_rest`` compares the segment's current value with the value it would have had by
    changing in the same proportion as the rest. When its interval contains zero the segment
    moves with the rest, and the change is not special to it. It is empty for a segment with
    fewer than 10 units on a side. With ``history``, the current contribution is also ranked
    among the contributions of earlier period pairs."""
    if not 0 < level < 1:
        raise WhatChangedError("level must be between 0 and 1")
    if n_boot < 2:
        raise WhatChangedError("n_boot must be at least 2")
    if unit is not None and unit not in df.columns:
        raise WhatChangedError(f"unknown column {unit!r} for the unit")
    params: dict[str, Any] = {"n_boot": n_boot, "level": level, "seed": seed, "unit": unit}
    params["searched"] = list(searched) if searched else None
    if not segments:
        empty = pd.DataFrame(
            columns=[
                "segment",
                "contribution",
                "ci_low",
                "ci_high",
                "within_noise",
                "gap_to_rest",
                "gap_low",
                "gap_high",
                "moves_with_rest",
            ]
        )
        return NoiseCheck(metric.name, unit, empty, None, params)
    rng = np.random.default_rng(seed)
    sides = []
    for value in (baseline, current):
        rows = df[df[split] == value]
        if rows.empty:
            raise WhatChangedError(f"no rows have {split} == {value!r}")
        matrix = _unit_matrix(rows, metric, unit, segments)
        sides.append((matrix.sum(axis=0), _bootstrap_sums(matrix, n_boot, rng), matrix.shape[0]))
    (point0, boot0, units0), (point1, boot1, units1) = sides
    tail = (1 - level) / 2
    rows_out = []
    current_values: dict[str, float] = {}
    for i, seg in enumerate(segments):
        k = 2 + 2 * i

        point = float(
            contribution(
                metric,
                point0[0],
                point0[1],
                point1[0],
                point1[1],
                point0[k],
                point0[k + 1],
                point1[k],
                point1[k + 1],
            )
        )
        draws = np.asarray(
            contribution(
                metric,
                boot0[:, 0],
                boot0[:, 1],
                boot1[:, 0],
                boot1[:, 1],
                boot0[:, k],
                boot0[:, k + 1],
                boot1[:, k],
                boot1[:, k + 1],
            )
        )
        draws = draws[np.isfinite(draws)]
        low, high = (float(q) for q in np.quantile(draws, [tail, 1 - tail]))
        current_values[seg.label()] = point
        rows_out.append(
            {
                "segment": seg.label(),
                "contribution": point,
                "ci_low": low,
                "ci_high": high,
                "within_noise": bool(low <= 0.0 <= high),
                "units_baseline": units0,
                "units_current": units1,
            }
        )
    keys = [tuple(sorted(seg.conditions, key=lambda c: c[0])) for seg in segments]
    groups = {tuple(sorted(name for name, _ in key)) for key in keys}
    if searched:
        deepest = max(len(key) for key in keys)
        for size in range(1, deepest + 1):
            groups |= {tuple(sorted(c)) for c in combinations(searched, size)}
    family = _family(
        df,
        metric,
        split,
        (baseline, current),
        sorted(groups),
        unit,
        n_boot,
        np.random.default_rng(seed),
    )
    places = [family.index.get(key) for key in keys]
    over = np.full(len(family.index), searched is not None)
    over[[p for p in places if p is not None]] = True
    low_all, high_all = _bands(family.contribution, family.contribution_draws, level, over)
    gap_low, gap_high = _bands(family.gap, family.gap_draws, level, over)
    for row, place in zip(rows_out, places, strict=True):
        if searched and place is not None:
            low, high = float(low_all[place]), float(high_all[place])
            row["ci_low"], row["ci_high"] = low, high
            row["within_noise"] = not (low > 0.0 or high < 0.0)
        tested = place is not None and bool(np.isfinite(gap_low[place]))
        low, high = (float(gap_low[place]), float(gap_high[place])) if tested else (np.nan, np.nan)
        row["gap_to_rest"] = float(family.gap[place]) if tested else np.nan
        row["gap_low"], row["gap_high"] = low, high
        row["moves_with_rest"] = bool(low <= 0.0 <= high) if tested else None
    sampling = pd.DataFrame(rows_out)
    past = None
    if history:
        past = _history_frame(df, metric, split, segments, current_values, history)
    return NoiseCheck(metric.name, unit, sampling, past, params)
