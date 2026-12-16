#!/usr/bin/env python3
"""Where the generator loses to the paper's straightness rule -- and what a Bezier geometry can and
cannot fix.

Outputs:
  * the human straightness distribution (raw Balabit corpus, straightness = chord / path length),
  * the mapping S <-> lateral deviation h/d for a shallow bow, S = 1/(1 + (8/3)(h/d)^2),
  * the generator's *planned* straightness distribution (n = 200, seed sweep),
  * the calibration table a Bezier chain would consume: target S -> required h/d.

Deterministic: fixed sample cap and seed sweep, no network, no pointer input.

Usage: python3 scripts/bezier_calibration.py [--json ../bezier_calibration.json]
"""
import argparse, json, math, os, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, "measurement"))
import numpy as np            # noqa: E402
import kinematics as K        # noqa: E402
from generator import Generator  # noqa: E402

RULE_S = 0.9925


def straightness(pts):
    a = np.array([(p[1], p[2]) for p in pts], float)
    if len(a) < 2:
        return None
    L = float(np.hypot(*np.diff(a, axis=0).T).sum())
    d = math.dist(a[0], a[-1])
    return d / L if L else None


def h_over_d(s):
    """Invert S = 1/(1 + (8/3)(h/d)^2): the lateral deviation a shallow bow needs to reach S."""
    return math.sqrt(max(0.0, (1.0 / s - 1.0) * 3.0 / 8.0))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", default=os.path.join(HERE, "bezier_calibration.json"))
    ap.add_argument("--cap", type=int, default=6000)
    a = ap.parse_args()

    bal = K.load_balabit(os.path.join(REPO, "measurement", "data", "Mouse-Dynamics-Challenge"))
    raw = []
    for user in sorted(bal):
        for seg in bal[user]:
            v = straightness(seg["pts"])
            if v and len(seg["pts"]) > 5:
                raw.append(v)
        if len(raw) >= a.cap:
            break
    raw = np.array(raw)

    planned = []
    for seed in range(200):
        g = Generator(seed=seed, rate=125)
        pts, _ = g.plan((900.0, 800.0), (300.0, 300.0))
        v = straightness(pts)
        if v:
            planned.append(v)
    planned = np.array(planned)

    bench = json.load(open(os.path.join(HERE, "bench_kinematics.json")))
    out = {
        "rule": {"S": RULE_S, "min_h_over_d": h_over_d(RULE_S), "path_excess_at_rule": 1 / RULE_S - 1},
        "humans_raw_balabit": {
            "n": int(len(raw)),
            "median_S": float(np.median(raw)), "p10": float(np.percentile(raw, 10)),
            "p90": float(np.percentile(raw, 90)), "max": float(raw.max()),
            "median_h_over_d": h_over_d(float(np.median(raw))),
            "share_above_rule": float((raw > RULE_S).mean()),
            "note": "raw corpus, before measurement/kinematics.py's 50 Hz resampling; the paper's "
                    "feature-space held-out median is 0.827 for the same human data"},
        "generator_planned": {
            "n": int(len(planned)), "median_S": float(np.median(planned)),
            "p10": float(np.percentile(planned, 10)), "p90": float(np.percentile(planned, 90)),
            "max": float(planned.max()),
            "median_h_over_d": h_over_d(float(np.median(planned))),
            "share_that_would_breach_if_delivered": float((planned > RULE_S).mean()),
            "bow_draw": "abs(N(0, 0.045)) of the chord; it exceeds the required h/d in a minority of draws"},
        "delivered": {lab: {"median_S": bench["traces"][lab]["median"]["straightness"],
                            "h_over_d": h_over_d(bench["traces"][lab]["median"]["straightness"]),
                            "margin_x_rule_minimum": h_over_d(bench["traces"][lab]["median"]["straightness"]) / h_over_d(RULE_S),
                            "rule_flags": f"{bench['traces'][lab]['flagged_rule']}/{bench['traces'][lab]['movements']}",
                            "clf_flags": f"{bench['traces'][lab]['flagged_clf']}/{bench['traces'][lab]['movements']}"}
                     for lab in ("esmooth", "physio") if lab in bench["traces"]},
        "calibration_targets": {f"S={s:.3f}": {"h_over_d": h_over_d(s), "path_excess": 1 / s - 1}
                                for s in (0.9925, 0.95, 0.90, 0.85, 0.827, 0.80)},
    }
    print(f"rule S={RULE_S}: minimum lateral deviation h/d = {out['rule']['min_h_over_d']:.3f} "
          f"(path-length excess {(1/RULE_S-1):.2%})")
    print(f"humans (raw, n={len(raw)}): median S {out['humans_raw_balabit']['median_S']:.3f} "
          f"-> h/d {out['humans_raw_balabit']['median_h_over_d']:.3f}; "
          f"{out['humans_raw_balabit']['share_above_rule']:.2%} above the rule")
    print(f"generator planned (n={len(planned)}): median S {out['generator_planned']['median_S']:.3f} "
          f"-> h/d {out['generator_planned']['median_h_over_d']:.3f}; "
          f"{out['generator_planned']['share_that_would_breach_if_delivered']:.1%} of moves would breach if delivered as planned")
    for lab, d in out["delivered"].items():
        print(f"delivered {lab:8s}: S {d['median_S']:.3f} -> h/d {d['h_over_d']:.3f} "
              f"({d['margin_x_rule_minimum']:.2f}x the rule minimum); rule {d['rule_flags']}, classifier {d['clf_flags']}")
    print("\ncalibration table a Bezier chain would consume:")
    for k, v in out["calibration_targets"].items():
        print(f"  {k}  ->  h/d {v['h_over_d']:.3f}   path-length excess {v['path_excess']:.1%}")
    json.dump(out, open(a.json, "w"), indent=1)
    print(f"\nwrote {a.json}")


if __name__ == "__main__":
    main()
