#!/usr/bin/env python3
"""How faithfully does an XTest injection path deliver the trajectory we planned?

This is the measurement that decides whether a local "0% flagged" result means anything. A detector
that only fires on straight paths will report 0% for *any* sufficiently distorted trace -- including
one mangled by the compositor. So we log the intent (the planned samples) alongside what the page
actually received, and compare them per movement:

    coverage          |delivered displacement| / |planned displacement|
    endpoint error    px between the planned target and where the browser saw the pointer stop, after
                      removing the window-to-viewport offset (plans are in screen px, the page logs
                      clientX/Y). The run does not record the viewport origin, so the offset is estimated
                      as the median of (planned start - first delivered sample) over the run's movements;
                      the uncorrected distance is kept as endpoint_error_raw_px.
    straightness      delivered vs planned (displacement / path length)
    samples           delivered count at the browser, vs planned count at the injection rate

Usage: python3 scripts/injection_fidelity.py --moves 8 --label fid
       python3 scripts/injection_fidelity.py --label fid --reanalyze   # recompute from committed plan + trace
"""
import argparse, json, math, os, sys, time

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, "measurement"))
import numpy as np                      # noqa: E402
import kinematics as K                  # noqa: E402
from bench_kinematics import trace_sessions          # noqa: E402


def straight(pts):
    if len(pts) < 2:
        return 1.0
    a = np.array(pts, float)
    step = np.hypot(*np.diff(a, axis=0).T)
    L = step.sum()
    d = math.hypot(a[-1, 0] - a[0, 0], a[-1, 1] - a[0, 1])
    return float(d / L) if L else 1.0


def delivered_movements(path, skip=0):
    """Segments exactly as measurement/kinematics.py would cut them, in page coordinates.

    `skip` = trace lines written before this run started (plan field `trace_start_line`; plans recorded
    before that field existed come from single-run traces and use 0)."""
    segs = []
    for sess in trace_sessions(path, skip=skip):  # one clock per page session; never merge across reloads
        ev = []
        for e in sess:
            for d in e.get("disp", []):
                k = "m" if ("down" not in d and "up" not in d) else ("d" if "down" in d else "x")
                ev.append((k, d["t"] / 1000.0, d["x"], d["y"]))
        ev.sort(key=lambda r: r[1])
        segs += K.segments(ev)
    return segs


def inject(a):
    """Drive the replica window with XTest and return the plans (live run only)."""
    import random, subprocess
    from generator import Generator, XTest, cursor_pos
    rng = random.Random(a.seed)
    gen = Generator(seed=a.seed, rate=a.rate)
    # window geometry
    wid = subprocess.run(["xdotool", "search", "--name", "liarjs local challenge"],
                         capture_output=True, text=True).stdout.split()
    if not wid:
        raise SystemExit("replica window not found")
    g = {}
    for l in subprocess.run(["xdotool", "getwindowgeometry", "--shell", wid[0]],
                            capture_output=True, text=True).stdout.split("\n"):
        if "=" in l:
            k, v = l.split("=", 1)
            g[k] = int(v)
    # label the page
    subprocess.run(["xdotool", "windowactivate", wid[0]])
    subprocess.run(["xdotool", "key", "--clearmodifiers", "ctrl+l"]); time.sleep(0.3)
    subprocess.run(["xdotool", "type", "--delay", "12",
                    f"http://127.0.0.1:8801/liarjs-challenge?label={a.label}"])
    subprocess.run(["xdotool", "key", "Return"]); time.sleep(2.0)
    # the trace file is appended to across runs: remember where this run starts, after the old page's
    # pagehide flush has landed and before any movement is injected
    trace = os.path.join(HERE, "traces", a.label + ".jsonl")
    start = sum(1 for _ in open(trace)) if os.path.exists(trace) else 0
    em = XTest()
    plans = []
    for i in range(a.moves):
        p0 = cursor_pos()
        tgt = (round(rng.uniform(g["X"] + 150, g["X"] + g["WIDTH"] - 150)),
               round(rng.uniform(g["Y"] + 180, g["Y"] + g["HEIGHT"] - 150)))
        pts, dwell = gen.plan(p0, tgt)
        t0 = time.perf_counter()
        for (t, x, y) in pts:
            em.move(x, y)
            d = t0 + t - time.perf_counter()
            if d > 0:
                time.sleep(d)
        em.click()
        plans.append({"idx": i, "trace_start_line": start, "p0": p0, "p1": tgt, "n_planned": len(pts), "planned": [(round(x, 2), round(y, 2)) for _, x, y in pts]})
        print(f"move {i}: planned {len(pts)} samples {p0} -> {tgt}", flush=True)
        time.sleep(a.gap)
    return plans


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--moves", type=int, default=8)
    ap.add_argument("--label", default="fid")
    ap.add_argument("--rate", type=float, default=500.0)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--gap", type=float, default=1.3)
    ap.add_argument("--reanalyze", action="store_true",
                    help="skip injection; recompute from traces/<label>.plan.json and .jsonl")
    a = ap.parse_args()
    plan_path = os.path.join(HERE, "traces", a.label + ".plan.json")
    if a.reanalyze:
        plans = json.load(open(plan_path))
    else:
        plans = inject(a)
        json.dump(plans, open(plan_path, "w"), indent=1)
        time.sleep(1.5)
    analyze(a, plans)


def analyze(a, plans):
    skip = plans[0].get("trace_start_line", 0) if plans else 0
    segs = delivered_movements(os.path.join(HERE, "traces", a.label + ".jsonl"), skip)
    m = min(len(segs), len(plans))
    # window-to-viewport offset (screen px -> clientX/Y), estimated from movement *starts* so the
    # endpoint comparison does not calibrate itself
    offs = [(plans[i]["p0"][0] - segs[i]["pts"][0][1], plans[i]["p0"][1] - segs[i]["pts"][0][2]) for i in range(m)]
    off = (float(np.median([o[0] for o in offs])), float(np.median([o[1] for o in offs]))) if m else (0.0, 0.0)
    spread = max((math.dist(o, off) for o in offs), default=0.0)
    print(f"\ndelivered movements: {len(segs)} of {len(plans)} planned")
    print(f"viewport offset estimate {off[0]:.1f},{off[1]:.1f} px (max per-move deviation {spread:.1f} px)")
    print(f"{'#':>2} {'planned n':>9} {'deliv n':>7} {'cover':>6} {'end err px':>10} {'raw px':>7} {'straight plan':>13} {'straight deliv':>14}")
    rows = []
    for i in range(m):
        pl, sg = plans[i], segs[i]
        dp = pl["planned"]
        dlen = math.dist(pl["p0"], pl["p1"])
        dv = [(p[1], p[2]) for p in sg["pts"]]
        cov = (math.dist(dv[0], dv[-1]) / dlen) if dlen else float("nan")
        raw_err = math.dist(dv[-1], pl["p1"])
        end_err = math.dist(dv[-1], (pl["p1"][0] - off[0], pl["p1"][1] - off[1]))
        sp, sd = straight(dp), straight(dv)
        rows.append({"idx": i, "planned_n": pl["n_planned"], "delevered_n": len(dv), "coverage": cov,
                     "endpoint_error_px": end_err, "endpoint_error_raw_px": raw_err,
                     "viewport_offset_px": list(off), "viewport_offset_max_dev_px": spread,
                     "viewport_offset_source": "estimated: median(planned p0 - first delivered sample); not recorded by the run",
                     "straightness_planned": sp, "straightness_delivered": sd})
        print(f"{i:>2} {pl['n_planned']:>9} {len(dv):>7} {cov:>6.2f} {end_err:>10.1f} {raw_err:>7.1f} {sp:>13.3f} {sd:>14.3f}")
    if rows:
        print(f"\nmedian coverage {np.median([r['coverage'] for r in rows]):.2f}  "
              f"median endpoint error {np.median([r['endpoint_error_px'] for r in rows]):.1f}px "
              f"(raw {np.median([r['endpoint_error_raw_px'] for r in rows]):.1f}px)  "
              f"median straightness planned {np.median([r['straightness_planned'] for r in rows]):.3f} -> "
              f"delivered {np.median([r['straightness_delivered'] for r in rows]):.3f}")
    json.dump(rows, open(os.path.join(HERE, "traces", a.label + ".fidelity.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
