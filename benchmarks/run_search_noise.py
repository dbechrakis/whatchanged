"""The benchmark of docs/benchmark-plan-2.md. Writes search_noise.json next to it."""

from __future__ import annotations

import argparse
import json
import os
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any

import numpy as np

from whatchanged import compare
from whatchanged.synthetic import planted

SHAPES = ((3, 8), (5, 4), (3, 20))
FIRST_SEED = 200_000
CELLS = (
    ("null", 0.10),
    ("uniform", 0.02),
    ("uniform", 0.10),
    ("one_element", 0.10),
    ("two_elements", 0.10),
    ("mix_shift", 0.10),
)
FIELDS = ("named", "kept_before", "kept", "kept_and_differs", "planted_before", "planted_kept")
FIELDS += ("planted_kept_and_differs",)


def one_run(job: tuple[str, float, str, int, int]) -> dict[str, bool]:
    scenario, effect, noise, shape, i = job
    n_dims, n_elements = SHAPES[shape]
    p = planted(
        scenario,
        seed=FIRST_SEED + 1000 * shape + i,
        n_dims=n_dims,
        n_elements=n_elements,
        effect=effect,
        noise=noise,
        rows=5000,
    )
    c = compare(p.table, p.metric, p.split, p.baseline, p.current, p.dimensions)
    named = c.explain()
    if not named.found:
        return dict.fromkeys(FIELDS, False)
    segments = list(named.segments)
    before = c.noise(unit=p.unit, segments=segments, n_boot=200, searched=False).sampling
    after = c.noise(unit=p.unit, segments=segments, n_boot=200, searched=True).sampling
    is_planted = np.array([s.conditions in p.planted for s in segments])
    old = ~before["within_noise"].to_numpy(bool)
    kept = ~after["within_noise"].to_numpy(bool)
    differs = np.array([m is False for m in after["moves_with_rest"]])
    masks = (old, kept, kept & differs, old & is_planted, kept & is_planted)
    masks += (kept & differs & is_planted,)
    return dict(zip(FIELDS, (True, *(bool(m.any()) for m in masks)), strict=True))


def main() -> None:
    parser = argparse.ArgumentParser(description="Benchmark the noise check after a search")
    parser.add_argument("--seeds", type=int, default=100)
    parser.add_argument("--output", default=str(Path(__file__).parent / "search_noise.json"))
    args = parser.parse_args()
    jobs = [
        (scenario, effect, noise, shape, i)
        for scenario, effect in CELLS
        for noise in ("low", "high")
        for shape in range(len(SHAPES))
        for i in range(args.seeds)
    ]
    with ProcessPoolExecutor(os.cpu_count()) as pool:
        runs = list(zip(jobs, pool.map(one_run, jobs, chunksize=8), strict=True))

    def share(field: str, **where: Any) -> float:
        names = ("scenario", "effect", "noise")
        chosen = [
            r[field]
            for job, r in runs
            if all(dict(zip(names, job, strict=False))[k] == v for k, v in where.items())
        ]
        return float(np.mean(chosen))

    table = [
        {"scenario": s, "effect": e, "noise": n, "runs": len(SHAPES) * args.seeds}
        | {f: share(f, scenario=s, effect=e, noise=n) for f in FIELDS}
        for s, e in CELLS
        for n in ("low", "high")
    ]
    c1 = share("kept", scenario="null")
    c2 = share("kept_and_differs", scenario="uniform")
    c3 = share("planted_kept_and_differs", scenario="one_element", noise="low")
    result = {
        "seeds": args.seeds,
        "first_seed": FIRST_SEED,
        "expectations": {
            "C1": {"passed": c1 < 0.10, "value": c1},
            "C2": {"passed": c2 < 0.10, "value": c2},
            "C3": {"passed": c3 >= 0.90, "value": c3},
        },
        "table": table,
    }
    Path(args.output).write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps(result["expectations"], indent=1))


if __name__ == "__main__":
    main()
