#!/usr/bin/env python3
"""Exports the data behind the cost-shift embed to app/src/content/assets/data/cost_shift.json.

The values are imported from analysis/figure_cost_shift.py (module top level only; its main() is guarded),
never copied, so the web embed and figures/cost_shift.* share one source of truth. Each exported value has an
entry in `source` naming file and constant. analysis/params.json is read and fingerprinted in `inputs`, but no
value comes from it: the figure carries no parameter-derived number (docs/web-edition.md section 0).

Run: python3 -I web/tools/export_embed_data.py   (also called by paper_to_mdx.py)
Deterministic: sorted keys, fixed indentation, trailing newline, no timestamps.
"""
import hashlib
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
FIGURE = os.path.join(REPO, "analysis", "figure_cost_shift.py")
PARAMS = os.path.join(REPO, "analysis", "params.json")
OUT = os.path.join(REPO, "web", "app", "src", "content", "assets", "data", "cost_shift.json")

sys.dont_write_bytecode = True  # keep analysis/__pycache__ untouched


def _sha256(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def build():
    spec = importlib.util.spec_from_file_location("figure_cost_shift", FIGURE)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)  # defines constants; main() only runs under __main__
    with open(PARAMS, encoding="utf-8") as fh:
        json.load(fh)  # must parse; fingerprinted below

    types, attackers, costs, colors, grid = list(mod.TYPES), list(mod.ATTACKERS), list(mod.COSTS), list(mod.COLORS), [list(r) for r in mod.GRID]
    assert len(grid) == len(types) and all(len(r) == len(attackers) for r in grid)
    assert all(isinstance(v, int) and 0 <= v < len(costs) for r in grid for v in r)
    fig = "analysis/figure_cost_shift.py"
    return {
        "types": types,
        "attackers": attackers,
        "costs": costs,
        "colors": colors,
        "grid": grid,
        "source": {
            "types": f"{fig}:TYPES",
            "attackers": f"{fig}:ATTACKERS",
            "costs": f"{fig}:COSTS",
            "colors": f"{fig}:COLORS (the PDF palette; the embed maps ctx.colors() instead)",
            "grid": f"{fig}:GRID (row = TYPES index, column = ATTACKERS index, value = COSTS index; F,P,K,A,D = range(5))",
        },
        "inputs": {
            "analysis/figure_cost_shift.py": _sha256(FIGURE),
            "analysis/params.json": _sha256(PARAMS),
        },
        "note": "Categorical assessment from analysis/figure_cost_shift.py, the authors' assessment and not a measurement; no value is derived from analysis/params.json.",
    }


def write(path=OUT):
    text = json.dumps(build(), indent=2, ensure_ascii=False, sort_keys=True) + "\n"
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if not os.path.exists(path) or open(path, encoding="utf-8").read() != text:
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
    return path


if __name__ == "__main__":
    print(write())
