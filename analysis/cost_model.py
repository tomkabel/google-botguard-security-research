"""Check the units and missing-data rules of the symbolic comparison in Section 5."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def unit_cost(items, count):
    """One mutually exclusive charge per ledger ID, in euros for the same cohort."""
    charges = {}
    for key, amount in items:
        if key in charges:
            raise ValueError(f"duplicate charge: {key}")
        charges[key] = amount
    if not count or None in charges.values():
        return None
    if count < 0:
        raise ValueError("negative denominator")
    return sum(charges.values()) / count


if __name__ == "__main__":
    params = json.loads((ROOT / "analysis/params.json").read_text())
    section = (ROOT / "paper.md").read_text().split("## 5. ")[1].split("## 6. ")[0]
    assert params["reporting_currency"] == "EUR" and params["valuation_date"] == "2026-12-16"
    assert "euros valued at 16 December 2026" in section
    assert "Table 5.1." in section and "€" not in section and "$" not in section
    assert unit_cost(params["cohort"].items(), 1) is None
    assert unit_cost([], 0) is None and unit_cost([], None) is None
    assert unit_cost([("usage", 0)], 1) == 0
    # Synthetic accounting checks only. The failed attempt stays in the numerator.
    charges = [("uncached", 3), ("failed", 1)]
    assert unit_cost(charges, 2) == 2 and unit_cost(charges, 1) == 4
    assert unit_cost([("acquisition", 10), ("residual", -4)], 2) == 3
    try:
        unit_cost(charges + charges, 2)
    except ValueError:
        pass
    else:
        raise AssertionError("overlapping charges counted twice")
    print("accounting OK: symbolic comparison, no estimated market prices")
