#!/usr/bin/env python3
"""Exports the data behind the web embeds to app/src/content/assets/data/.

cost_shift.json (embed d3-cost-shift), tier1_token_cost.json (d3-tier1-token-cost, Table 5.3) and
pass_intervals.json (d3-pass-intervals, Table 5.6). The two table exports parse the printed table rows of paper.md;
nothing is recomputed. Those rows are the canonical source because `make numbers` fails unless they match
analysis/cost_model.py (Table 5.3, from analysis/params.json) and measurement/analyze.py --check-paper (Table 5.6,
from measurement/results/summary.json and the raw logs) verbatim. Every exported value carries a `source` string
(paper.md line, table, row, column).

cost_shift.json:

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
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
FIGURE = os.path.join(REPO, "analysis", "figure_cost_shift.py")
PARAMS = os.path.join(REPO, "analysis", "params.json")
PAPER = os.path.join(REPO, "paper.md")
DATA_DIR = os.path.join(REPO, "web", "app", "src", "content", "assets", "data")
OUT = os.path.join(DATA_DIR, "cost_shift.json")
OUT_TIER1 = os.path.join(DATA_DIR, "tier1_token_cost.json")
OUT_PASS = os.path.join(DATA_DIR, "pass_intervals.json")

sys.dont_write_bytecode = True  # keep analysis/__pycache__ untouched


def _sha256(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def build():
    spec = importlib.util.spec_from_file_location("figure_cost_shift", FIGURE)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {FIGURE} as a module")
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


def _paper_table(lines, number):
    """Rows of the pipe table whose caption line is `Table: Table <number> ...`.
    Returns (caption, header_line, header, rows) with 1-based paper.md line numbers: rows = [(line, [cells])]."""
    fenced, fence = set(), None
    for i, l in enumerate(lines):                  # CommonMark fences: a caption-looking line inside one is an example
        m = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", l)
        if fence is None:
            if m and not (m.group(1)[0] == "`" and "`" in m.group(2)):
                fence = (m.group(1)[0], len(m.group(1)))
                fenced.add(i)
        else:
            fenced.add(i)
            if m and m.group(1)[0] == fence[0] and len(m.group(1)) >= fence[1] and not m.group(2).strip():
                fence = None
    cap = [i for i, l in enumerate(lines) if i not in fenced and l.startswith(f"Table: Table {number} ")]
    assert len(cap) == 1, f"Table {number}: caption not found exactly once in paper.md"
    i = cap[0] - 1
    while lines[i].strip() == "":
        i -= 1
    end = i
    while i >= 0 and lines[i].startswith("|"):
        i -= 1
    block = [(k + 1, [c.strip() for c in lines[k].strip().strip("|").split("|")]) for k in range(i + 1, end + 1)]
    assert len(block) >= 3 and set(block[1][1][0]) <= set("-: "), f"Table {number}: not a pipe table"
    header, body = block[0][1], block[2:]
    assert all(len(r) == len(header) for _, r in body), f"Table {number}: ragged rows"
    caption = lines[cap[0]][len("Table: "):].strip()
    return caption, block[0][0], header, body


def _usd(text, where):
    m = re.fullmatch(r"\$(\d+(?:\.\d+)?)", text)
    assert m, f"{where}: cannot parse {text!r} as a dollar amount"
    return float(m.group(1))


def build_tier1(lines):
    """Table 5.3: cost per clearance token vs per-device rate limit R, three scenarios (log-log lines)."""
    caption, head_line, header, rows = _paper_table(lines, "5.3")
    assert len(header) == 4 and header[0].startswith("Rate limit"), header
    scenarios = [{"id": sid, "label": header[k + 1], "source": f"paper.md:{head_line} Table 5.3 header, column {k + 2}"}
                 for k, sid in enumerate(["owned-low", "owned-high", "rented-mac"])]
    points = []
    for line, cells in rows:
        assert re.fullmatch(r"\d+", cells[0]), f"Table 5.3 line {line}: rate limit {cells[0]!r}"
        for k, sc in enumerate(scenarios):
            points.append({
                "rate_limit": int(cells[0]),
                "scenario": sc["id"],
                "text": cells[k + 1],
                "usd": _usd(cells[k + 1], f"Table 5.3 line {line}"),
                "source": f"paper.md:{line} Table 5.3, row R = {cells[0]}, column {k + 2} ({header[k + 1]})",
            })
    # The dashed reference: the paper's own sentence about "one cent" after the table.
    ref = [i for i, l in enumerate(lines) if "below one cent" in l]
    assert len(ref) == 1 and ref[0] + 1 > rows[-1][0], "Table 5.3: the 'below one cent' sentence moved"
    return {
        "x_label": header[0],
        "caption": caption,
        "scenarios": scenarios,
        "points": points,
        "reference": {
            "label": "one cent",
            "usd": 0.01,
            "source": f"paper.md:{ref[0] + 1} ('drops below one cent'); the value is the meaning of the phrase, not a table cell",
        },
        "source": {
            "points": "paper.md Table 5.3 body rows, printed strings parsed to numbers; each point has its own source",
            "scenarios": "paper.md Table 5.3 header cells",
        },
        "verified_by": "make numbers: analysis/cost_model.py (from analysis/params.json) asserts the table appears verbatim in paper.md section 5",
        "inputs": {"paper.md": _sha256(PAPER), "analysis/params.json": _sha256(PARAMS)},
    }


def build_pass_intervals(lines):
    """Table 5.6: passes on the nine unseen variants with the printed Wilson 95% intervals (forest plot)."""
    caption, head_line, header, rows = _paper_table(lines, "5.6")
    assert header[:4] == ["Agent", "Base form", "Variants v1–v9", "95% CI"], header
    out = []
    for idx, (line, cells) in enumerate(rows):
        agent, base, variants, ci, cost = cells
        m = re.fullmatch(r"(\d+)/(\d+)", variants)
        c = re.fullmatch(r"(\d+)%–(\d+)%", ci)
        assert m and c, f"Table 5.6 line {line}: cannot parse {variants!r} / {ci!r}"
        k, n, lo, hi = int(m.group(1)), int(m.group(2)), int(c.group(1)), int(c.group(2))
        assert lo <= 100 * k / n <= hi, f"Table 5.6 line {line}: interval does not contain k/n"  # consistency check only
        code = re.search(r"\(([a-z-]+)\)$", agent)
        out.append({
            "id": f"row{idx}",
            "code": code.group(1) if code else None,
            "family": "scripted" if agent.startswith("Scripted") else "agent",  # from the printed label prefix, nothing measured
            "agent": agent,
            "base_form": base,
            "variants_text": variants,
            "successes": k,
            "runs": n,
            "ci_text": ci,
            "ci_low_pct": lo,
            "ci_high_pct": hi,
            "cost_per_success": cost,
            "source": f"paper.md:{line} Table 5.6, row {agent!r}",
        })
    return {
        "caption": caption,
        "columns": {"variants": header[2], "ci": header[3], "base_form": header[1], "cost": header[4]},
        "family_labels": {"scripted": "Scripted", "agent": "LLM or VLM agent"},
        "rows": out,
        "fields": {
            "family": "row label: 'scripted' when the printed agent name starts with 'Scripted', else 'agent' (grouping for color only)",
            "successes, runs": "column 'Variants v1–v9' (k/n)",
            "ci_low_pct, ci_high_pct": "column '95% CI' (printed Wilson interval, whole percent)",
            "base_form, cost_per_success": "columns 'Base form' and 'Cost per success' (printed strings)",
        },
        "verified_by": "make numbers: measurement/analyze.py --check-paper regenerates every row from measurement/results/summary.json and asserts it appears verbatim in paper.md",
        "inputs": {"paper.md": _sha256(PAPER), "measurement/results/summary.json": _sha256(os.path.join(REPO, "measurement", "results", "summary.json"))},
    }


def _write_json(path, obj):
    text = json.dumps(obj, indent=2, ensure_ascii=False, sort_keys=True) + "\n"
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if not os.path.exists(path) or open(path, encoding="utf-8").read() != text:
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
    return path


def write(path=OUT):
    return _write_json(path, build())


def write_all():
    with open(PAPER, encoding="utf-8") as fh:
        lines = fh.read().split("\n")
    return [write(), _write_json(OUT_TIER1, build_tier1(lines)), _write_json(OUT_PASS, build_pass_intervals(lines))]


if __name__ == "__main__":
    print("\n".join(write_all()))
