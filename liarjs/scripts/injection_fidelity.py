#!/usr/bin/env python3
"""How faithfully does an XTest injection path deliver the trajectory we planned?

This is the measurement that decides whether a local "0% flagged" result means anything. A detector
that only fires on straight paths will report 0% for *any* sufficiently distorted trace -- including
one mangled by the compositor. So we log the intent (the planned samples) alongside what the page
actually received, and compare them per movement:

    coverage          |delivered displacement| / |planned displacement|
    endpoint error    px between the planned target and where the browser saw the pointer stop
    straightness      delivered vs planned (displacement / path length)
    samples           delivered count at the browser, vs planned count at the injection rate

Usage: python3 scripts/injection_fidelity.py --moves 8 --label fid
"""
import argparse, json, math, os, sys, time

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, "measurement"))
import numpy as np                      # noqa: E402
import kinematics as K                  # noqa: E402
from generator import Generator, XTest, cursor_pos   # noqa: E402


def straight(pts):
    if len(pts) < 2:
        return 1.0
    a = np.array(pts, float)
    step = np.hypot(*np.diff(a, axis=0).T)
    L = step.sum()
    d = math.hypot(a[-1, 0] - a[0, 0], a[-1, 1] - a[0, 1])
    return float(d / L) if L else 1.0


def delivered_movements(path):
    """Segments exactly as measurement/kinematics.py would cut them, in page coordinates."""
    ev = []
    for line in open(path):
        e = json.loads(line)
        for d in e.get("disp", []):
            k = "m" if ("down" not in d and "up" not in d) else ("d" if "down" in d else "x")
            ev.append((k, d["t"] / 1000.0, d["x"], d["y"]))
    ev.sort(key=lambda r: r[1])
    return K.segments(ev)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--moves", type=int, default=8)
    ap.add_argument("--label", default="fid")
    ap.add_argument("--rate", type=float, default=500.0)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--gap", type=float, default=1.3)
    a = ap.parse_args()
    import random, subprocess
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
        plans.append({"idx": i, "p0": p0, "p1": tgt, "n_planned": len(pts), "planned": [(round(x, 2), round(y, 2)) for _, x, y in pts]})
        print(f"move {i}: planned {len(pts)} samples {p0} -> {tgt}", flush=True)
        time.sleep(a.gap)
    json.dump(plans, open(os.path.join(HERE, "traces", a.label + ".plan.json"), "w"), indent=1)
    time.sleep(1.5)
    segs = delivered_movements(os.path.join(HERE, "traces", a.label + ".jsonl"))
    print(f"\ndelivered movements: {len(segs)} of {len(plans)} planned")
    print(f"{'#':>2} {'planned n':>9} {'deliv n':>7} {'cover':>6} {'end err px':>10} {'straight plan':>13} {'straight deliv':>14}")
    rows = []
    m = min(len(segs), len(plans))
    for i in range(m):
        pl, sg = plans[i], segs[i]
        dp = pl["planned"]
        dlen = math.dist(pl["p0"], pl["p1"])
        dv = [(p[1], p[2]) for p in sg["pts"]]
        cov = (math.dist(dv[0], dv[-1]) / dlen) if dlen else float("nan")
        end_err = math.dist(dv[-1], pl["p1"])
        sp, sd = straight(dp), straight(dv)
        rows.append({"idx": i, "planned_n": pl["n_planned"], "delevered_n": len(dv), "coverage": cov,
                     "endpoint_error_px": end_err, "straightness_planned": sp, "straightness_delivered": sd})
        print(f"{i:>2} {pl['n_planned']:>9} {len(dv):>7} {cov:>6.2f} {end_err:>10.1f} {sp:>13.3f} {sd:>14.3f}")
    if rows:
        print(f"\nmedian coverage {np.median([r['coverage'] for r in rows]):.2f}  "
              f"median endpoint error {np.median([r['endpoint_error_px'] for r in rows]):.1f}px  "
              f"median straightness planned {np.median([r['straightness_planned'] for r in rows]):.3f} -> "
              f"delivered {np.median([r['straightness_delivered'] for r in rows]):.3f}")
    json.dump(rows, open(os.path.join(HERE, "traces", a.label + ".fidelity.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
