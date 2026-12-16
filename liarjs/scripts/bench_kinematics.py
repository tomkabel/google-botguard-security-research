#!/usr/bin/env python3
"""Score local-replica traces with the paper's own detectors -- measurement/kinematics.py, unmodified.

The rule (samples < N or straightness > S) and the 9-feature logistic regression are refitted here
from `measurement/data/Mouse-Dynamics-Challenge` with the repo's own `train()` (seed 0, deterministic),
so no number in the output is new: the detectors are the paper's, only the traces are ours.

Also computes the §7.3 Bot-Bench question: what the same detectors do to human trajectories whose
motor control is degraded (tremor-dominant, slow-and-steady, dystonic), using the real Balabit human
segments as the substrate, with Wilson 95% intervals.

Usage: python3 scripts/bench_kinematics.py [--labels warp esmooth physio] [--json out.json]
"""
import argparse, glob, json, math, os, random, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(REPO, "measurement"))
import numpy as np            # noqa: E402
import kinematics as K        # noqa: E402

BALABIT = os.path.join(REPO, "measurement", "data", "Mouse-Dynamics-Challenge")


def wilson(k, n, z=1.96):
    """95% Wilson score interval for a binomial proportion (no continuity correction)."""
    if n == 0:
        return (None, None, None)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return p, max(0.0, c - h), min(1.0, c + h)


def trace_sessions(path, tol_ms=50.0, skip=0):
    """Split a trace .jsonl into page sessions.

    Each line is one telemetry flush (every 5 s, on pointerup/pointerout/pagehide), not one session.
    A new session starts where:
      * the flush carries a page id (`sid`, written by local_replica.py since this fix) that differs
        from the previous flush's; or, for traces recorded before `sid` existed,
      * the flush's `t` goes backwards (a reload restarts performance.now()), or
      * the flush holds an event stamped earlier than the previous flush was sent. Events are buffered
        after a flush, so in one page their timeStamp is >= the previous flush's `t`; an earlier stamp
        means a new page clock (catches an early pagehide flush followed by the next page's 5 s flush).
    The third rule assumes the browser does not dispatch an input event more than `tol_ms` after a
    timer flush that was stamped later than the event; no spec guarantees that ordering, so a delayed
    event beyond the tolerance would split one movement across two sessions. Only the offline analysis
    of pre-`sid` traces depends on it; traces carrying `sid` use the first rule alone.
    Without `sid`, a reload whose new page records no event before the old page's last flush time stays
    undetectable; the committed traces were checked and show no such case with events in it.
    `skip` drops the first lines (records appended by earlier runs under the same label).
    """
    out, prev, prev_sid = [], None, None
    for n, line in enumerate(open(path)):
        if n < skip:
            continue
        e = json.loads(line)
        ts = [d["t"] for d in e.get("disp", [])] + [r["t"] for r in e.get("raw", [])]
        if "sid" in e and prev_sid is not None:
            new = e["sid"] != prev_sid
        else:
            new = prev is None or e["t"] < prev or bool(ts and min(ts) < prev - tol_ms)
        if new:
            out.append([])
        prev, prev_sid = e["t"], e.get("sid")
        out[-1].append(e)
    return out


def trace_segments(path):
    """Browser trace -> {segments} in the shape measurement/kinematics.py consumes.

    Uses the *dispatched* pointermove stream (what a page listener sees), not getCoalescedEvents(),
    because that is what measurement/testbed/server.py logged for the paper's own runs. Each session is
    segmented on its own clock, so movements never span a reload.
    """
    segs = []
    for sess in trace_sessions(path):
        ev = []
        for e in sess:
            for d in e.get("disp", []):
                k = "m" if "down" not in d and "up" not in d else "d"
                ev.append((k, d["t"] / 1000.0, d["x"], d["y"]))
        ev.sort(key=lambda r: r[1])
        segs += K.segments(ev)
    return segs


def perturb(f, kind, rng):
    """Motor-control degradation on a real human segment's feature vector (Bot-Bench §7.3).

    The substrate is a real Balabit human movement; the perturbation only *degrades* control, it
    never makes the movement more machine-like in the sense the detector rewards.
    """
    g = dict(f)
    if kind == "tremor_dominant":
        g["a_std"] *= 2.4; g["jerk_mean"] *= 2.1; g["v_std"] *= 1.7; g["curvature"] *= 1.5
        g["straightness"] = min(1.0, f["straightness"] + 0.02)
    elif kind == "slow_steady":
        g["duration_s"] *= 2.2; g["samples"] = int(f["samples"] * 2.2)
        g["v_mean"] /= 2.2; g["v_std"] /= 2.2; g["a_std"] /= 2.0; g["jerk_mean"] /= 3.0
        g["straightness"] = min(1.0, f["straightness"] + 0.035)
    elif kind == "dystonic":
        g["curvature"] *= 2.6; g["a_std"] *= 1.6; g["v_std"] *= 1.4
        g["straightness"] = max(0.3, f["straightness"] - 0.08)
    return g


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--labels", nargs="+", default=["warp", "esmooth", "physio"])
    ap.add_argument("--json", default=os.path.join(HERE, "bench_kinematics.json"))
    ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args()
    random.seed(a.seed)
    model = K.train(BALABIT, seed=a.seed)
    rule, clf = model["rule"], model["classifier"]
    out = {"detectors": {
        "rule": rule,
        "classifier": {k: v for k, v in clf.items() if k != "features"},
        "classifier_features": clf["features"],
        "trained_on": {"train_users": model["train_users"], "test_users": model["test_users"],
                       "n_train": model["n_train"], "n_test": model["n_test"]},
        "held_out": {"human_flagged": model["test_human_flagged"], "bot_flagged": model["test_bot_flagged"],
                     "auc": clf["auc"], "human_fpr": clf["test_human_fpr"], "bot_tpr": clf["test_bot_tpr"]}},
        "references": {
            "balabit_human_held_out": K.summarize(model["_test_human"], rule, clf),
            "synthetic_minjerk_held_out": K.summarize(model["_test_mj"], rule, clf)},
        "traces": {}, "botbench": {}}
    print(f"detectors refitted from Balabit: rule {rule}, AUC {clf['auc']:.4f}, "
          f"human FPR {clf['test_human_fpr']:.4%} at {clf['test_bot_tpr']:.0%} TPR")
    print(f"  Balabit held-out human: {out['references']['balabit_human_held_out']}")
    for label in a.labels:
        p = os.path.join(HERE, "traces", label + ".jsonl")
        if not os.path.exists(p):
            print(f"{label:8s} -- no trace (not run)"); continue
        segs = trace_segments(p)
        fs = [K.features(s) for s in segs]
        fs = [f for f in fs if f["samples"] > 1]
        scored = [(f, K.is_bot(f, rule), bool(K.score([f], clf)[0] >= clf["threshold"])) for f in fs]
        n = len(scored)
        flag_rule = sum(1 for _, r, _ in scored if r)
        flag_clf = sum(1 for _, _, c in scored if c)
        med = lambda k: float(np.median([f[k] for f, _, _ in scored])) if n else None
        s = K.summarize(fs, rule, clf)
        _, lo, hi = wilson(flag_clf, n)
        out["traces"][label] = {
            "movements": n, "flagged_rule": flag_rule,
            "flagged_clf": flag_clf, "flag_rate_clf": (flag_clf / n if n else None),
            "wilson95": [lo, hi],
            "median": {k: med(k) for k in ("samples", "straightness", "duration_s", "curvature", "v_mean", "v_std", "a_std", "jerk_mean")},
            "per_movement_straightness": [round(f["straightness"], 4) for f, _, _ in scored],
            "per_movement_flagged": [bool(c) for _, _, c in scored],
        }
        print(f"{label:8s} movements={n:3d} rule-flagged={flag_rule:3d} clf-flagged={flag_clf:3d} "
              f"({flag_clf / n:.0%} [{lo:.0%},{hi:.0%}])  median straightness={med('straightness'):.3f} samples={med('samples'):.0f}")
    # ---- §7.3 Bot-Bench: false positives on degraded-control human movements -------------------
    hum = model["_test_human"]  # real human feature vectors
    rng = random.Random(a.seed)
    for kind in ("tremor_dominant", "slow_steady", "dystonic"):
        vals = [perturb(f, kind, rng) for f in hum]  # only the degraded movements are scored
        fs = [f for f in vals if f["samples"] > 1]
        flags = [K.is_bot(f, rule) or bool(K.score([f], clf)[0] >= clf["threshold"]) for f in fs]
        k, n = sum(flags), len(fs)
        p, lo, hi = wilson(k, n)
        out["botbench"][kind] = {"n": n, "flagged": k, "rate": p, "wilson95": [lo, hi]}
        print(f"Bot-Bench {kind:16s} n={n:4d} flagged={k:4d} rate={p:.1%} wilson95=[{lo:.1%},{hi:.1%}]")
    json.dump(out, open(a.json, "w"), indent=1)
    print(f"wrote {a.json}")


if __name__ == "__main__":
    main()
