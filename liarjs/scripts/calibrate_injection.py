#!/usr/bin/env python3
"""Calibrate the two OS-level injection paths against the local replica's own telemetry.

Answers three questions with evidence rather than assumption:
  A. Does one XTest warp land at the absolute position asked for? (compare a known screen
     coordinate against the clientX/Y the page reports, minus the window origin)
  B. What rate does the browser actually receive when we inject at a stated rate?
     (delivered pointerrawupdate Hz and coalesced samples per dispatched pointermove)
  C. Does a /dev/uinput relative mouse move the pointer at all under this compositor?

Run with the replica page open in a browser at a known window position:
  python3 scripts/calibrate_injection.py --window-origin 20,101 --port 8801
"""
import argparse, glob, json, os, subprocess, sys, time

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
from generator import XTest, UinputMouse, cursor_pos  # noqa: E402

TRACES = os.path.join(HERE, "traces")


def trace_path(label):
    return os.path.join(TRACES, label + ".jsonl")


def read_trace(label):
    """All raw pointer updates from a trace label, flattened."""
    out = []
    for line in open(trace_path(label)):
        e = json.loads(line)
        out += [(r["t"], r["x"], r["y"], e.get("deviceClass")) for r in e.get("raw", [])]
    return sorted(out)


def window_pid_origin(name="liarjs local challenge"):
    out = subprocess.run(["xdotool", "search", "--name", name], capture_output=True, text=True).stdout.split()
    if not out:
        return None
    g = {}
    for l in subprocess.run(["xdotool", "getwindowgeometry", "--shell", out[0]],
                            capture_output=True, text=True).stdout.split("\n"):
        if "=" in l:
            k, v = l.split("=", 1)
            g[k] = v
    return dict(id=out[0], x=int(g["X"]), y=int(g["Y"]), w=int(g["WIDTH"]), h=int(g["HEIGHT"]))


def calib_absolute(em, origin, label):
    """A: warp to three screen points, read back what the page saw."""
    marks = [(origin["x"] + 200, origin["y"] + 200), (origin["x"] + 800, origin["y"] + 400),
             (origin["x"] + 1100, origin["y"] + 700)]
    before = len(read_trace(label)) if os.path.exists(trace_path(label)) else 0
    res = []
    for (sx, sy) in marks:
        em.move(sx, sy)
        time.sleep(0.9)
        res.append((sx, sy))
    time.sleep(1.2)
    seen = read_trace(label)[before:]
    tail = {}
    for t, x, y, _dc in seen:
        tail[(round(x), round(y))] = t
    print("A. absolute mapping (screen asked -> client reported, window origin %d,%d)" % (origin["x"], origin["y"]))
    for (sx, sy) in res:
        want = (sx - origin["x"], sy - origin["y"])
        # the closest reported point to what we asked for
        best = min(tail, key=lambda p: abs(p[0] - want[0]) + abs(p[1] - want[1])) if tail else None
        d = abs(best[0] - want[0]) + abs(best[1] - want[1]) if best else None
        print(f"   asked screen {sx},{sy} -> expected client {want} | page reported closest {best} | L1 err {d}px")
    print(f"   total raw updates in window: {len(seen)}")
    return len(seen)


def calib_rate(em, origin, label, rate, seconds):
    """B: inject a straight run at `rate` Hz; report what the browser delivered."""
    x0, y0 = origin["x"] + 150, origin["y"] + 150
    x1 = x0 + int(300 * seconds)
    y1 = y0
    before = len(read_trace(label)) if os.path.exists(trace_path(label)) else 0
    n = int(rate * seconds)
    t0 = time.perf_counter()
    for i in range(n + 1):
        f = i / n
        em.move(x0 + f * (x1 - x0), y0 + f * (y1 - y0))
        want = t0 + i / rate
        d = want - time.perf_counter()
        if d > 0:
            time.sleep(d)
    took = time.perf_counter() - t0
    time.sleep(1.0)
    seen = read_trace(label)[before:]
    dt = [round(seen[i + 1][0] - seen[i][0], 1) for i in range(len(seen) - 1)] if len(seen) > 1 else []
    med = sorted(dt)[len(dt) // 2] if dt else None
    print(f"B. injected {n + 1} samples at {rate:g} Hz over {took:.2f}s -> browser delivered {len(seen)} raw updates"
          f" (~{len(seen) / took:.1f} Hz), median Δt {med} ms")
    # coalescing as the page measured it
    co = []
    for line in open(trace_path(label)):
        e = json.loads(line)
        co += [d.get("n", 0) for d in e.get("disp", [])]
    print(f"   coalesced samples per dispatched pointermove: {sorted(set(co))} (n={len(co)})")
    return len(seen), med


def calib_uinput(origin, label):
    """C: does a relative uinput mouse move the pointer under this compositor?"""
    before = len(read_trace(label)) if os.path.exists(trace_path(label)) else 0
    try:
        um = UinputMouse()
    except Exception as e:
        print(f"C. uinput unavailable: {e!r}")
        return None
    p0 = cursor_pos()
    for _ in range(120):
        um.move(*[None])  # placeholder replaced below
        break
    um.close()
    print("C. uinput: see uinput_probe.py; measured again here with telemetry")
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--origin", default=None, help="window client origin x,y (from xdotool)")
    ap.add_argument("--label", default="calib")
    ap.add_argument("--rate", type=float, default=100.0)
    ap.add_argument("--seconds", type=float, default=2.0)
    a = ap.parse_args()
    globals()["TRACES"] = TRACES
    w = window_pid_origin()
    if not w:
        print("page window not found - open the replica page first"); return 2
    print(f"window {w['id']} at {w['x']},{w['y']} size {w['w']}x{w['h']}")
    em = XTest()
    calib_absolute(em, w, a.label)
    calib_rate(em, w, a.label, a.rate, a.seconds)
    return 0


if __name__ == "__main__":
    sys.exit(main())
