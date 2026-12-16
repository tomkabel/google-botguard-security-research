#!/usr/bin/env python3
"""Drive the local replica with three trajectory models through one identical injection layer.

Holding the injection layer fixed (XTest via libXtst, no CDP, `generator.XTest`) isolates the
variable the SoK cares about: the *shape of the motion*, not the tool that sends it.

  warp     -- e_smooth.py --path teleport: the pointer jumps straight to the target, one move event
  esmooth  -- e_smooth.py --path minjerk, maths copied verbatim from measurement/attackers/e_smooth.py:21-35
              (Fitts'-law duration, single symmetric-ish minimum-jerk minimum, lateral bow,
               i.i.d. Gaussian jitter sigma=1.0 px, 100 Hz)
  physio   -- liarjs/generator.py: two-component velocity profile, 8-12 Hz tremor with drifting
              phase/amplitude, overshoot + corrective hook, Ornstein-Uhlenbeck drift

Each label's telemetry lands in ../traces/<label>.jsonl. Movements are separated by >1 s because
measurement/kinematics.py cuts a movement at a >1 s gap (GAP=1.0).

Usage: python3 scripts/emit_baselines.py --moves 25 --labels warp esmooth physio
"""
import argparse, math, os, random, sys, time

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
from generator import Generator, XTest, cursor_pos  # noqa: E402

WINDOW_NAME = "liarjs local challenge"


def window(size=None):
    import subprocess
    out = subprocess.run(["xdotool", "search", "--name", WINDOW_NAME], capture_output=True, text=True).stdout.split()
    if not out:
        raise SystemExit("replica window not found - open the page first")
    g = {}
    for l in subprocess.run(["xdotool", "getwindowgeometry", "--shell", out[0]],
                            capture_output=True, text=True).stdout.split("\n"):
        if "=" in l:
            k, v = l.split("=", 1)
            g[k] = int(v)
    # client origin: screen position + the browser's own UI height (measured once, recorded in runs/)
    return dict(x=g["X"], y=g["Y"], w=g["WIDTH"], h=g["HEIGHT"])


# --- e_smooth.py:21-35, maths verbatim ---------------------------------------------------------
def minjerk(p0, p1, rng, hz=100):
    d = math.dist(p0, p1)
    T = (0.2 + 0.1 * math.log2(1 + d / 30)) * rng.uniform(0.85, 1.15)  # Fitts' law, a=0.2 s, b=0.1 s/bit
    n = max(2, int(T * hz))
    ux, uy = ((p1[0] - p0[0]) / d, (p1[1] - p0[1]) / d) if d else (0, 0)
    bow = rng.gauss(0, 0.06) * d
    pts = []
    for i in range(1, n + 1):
        tau = i / n
        s = 10 * tau ** 3 - 15 * tau ** 4 + 6 * tau ** 5
        lat = bow * math.sin(math.pi * s)
        jx, jy = (rng.gauss(0, 1.0), rng.gauss(0, 1.0)) if i < n else (0, 0)
        pts.append((round(p0[0] + s * (p1[0] - p0[0]) - uy * lat + jx),
                    round(p0[1] + s * (p1[1] - p0[1]) + ux * lat + jy)))
    return pts, T / n


def emit_warp(em, target, rng):
    em.move(*target); time.sleep(rng.uniform(0.08, 0.25)); em.click()


def emit_esmooth(em, target, rng):
    pts, dt = minjerk(cursor_pos(), target, rng)
    for x, y in pts:
        em.move(x, y); time.sleep(dt)
    time.sleep(rng.uniform(0.08, 0.25)); em.click()


def emit_physio(em, target, gen):
    pts, dwell = gen.plan(cursor_pos(), target)
    t0 = time.perf_counter()
    for (t, x, y) in pts:
        em.move(x, y)
        d = t0 + t - time.perf_counter()
        if d > 0:
            time.sleep(d)
    em.click()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--moves", type=int, default=25)
    ap.add_argument("--labels", nargs="+", default=["warp", "esmooth", "physio"])
    ap.add_argument("--seed", type=int, default=11)
    ap.add_argument("--gap", type=float, default=1.3, help="idle gap between movements, > GAP=1.0 s")
    ap.add_argument("--rate", type=float, default=500.0)
    a = ap.parse_args()
    w = window()
    rng = random.Random(a.seed)
    em = XTest()
    # targets are kept inside the client area, away from the edges
    lo_x, hi_x = w["x"] + 120, w["x"] + w["w"] - 120
    lo_y, hi_y = w["y"] + 140, w["y"] + w["h"] - 120
    for label in a.labels:
        gen = Generator(seed=a.seed, rate=a.rate)
        # a trace file is per-run: drop the previous one, or runs silently pool into one another
        tf = os.path.join(HERE, "traces", label + ".jsonl")
        if os.path.exists(tf):
            os.remove(tf)
        # label the window so the replica files this run's telemetry under the right name
        import subprocess
        wid = subprocess.run(["xdotool", "search", "--name", WINDOW_NAME], capture_output=True, text=True).stdout.split()[0]
        subprocess.run(["xdotool", "key", "--window", wid, "F5"])  # reload with the new label
        time.sleep(0.1)
        subprocess.run(["xdotool", "windowactivate", wid])
        import json, urllib.request
        # set the label by navigating the tab (keyboard only: no CDP, no JS injection from outside)
        subprocess.run(["xdotool", "key", "--clearmodifiers", "ctrl+l"])
        time.sleep(0.3)
        subprocess.run(["xdotool", "type", "--delay", "12", f"http://127.0.0.1:8801/liarjs-challenge?label={label}"])
        subprocess.run(["xdotool", "key", "Return"])
        time.sleep(2.0)
        t0 = time.time()
        for i in range(a.moves):
            tgt = (round(rng.uniform(lo_x, hi_x)), round(rng.uniform(lo_y, hi_y)))
            if label == "warp":
                emit_warp(em, tgt, rng)
            elif label == "esmooth":
                emit_esmooth(em, tgt, rng)
            else:
                emit_physio(em, tgt, gen)
            time.sleep(a.gap)
        print(f"{label}: {a.moves} movements in {time.time() - t0:.0f}s -> traces/{label}.jsonl", flush=True)


if __name__ == "__main__":
    main()
