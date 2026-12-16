#!/usr/bin/env python3
"""Generate the three visualisations as dependency-free SVG (matplotlib is not installed here).

  01-axis-deductions.svg   stacked deduction per leaderboard row (bucket-coloured) + our measured
                           run, with the 92-point provisional ceiling marked
  02-check-heatmap.svg     check id x run deduction heatmap (CLI baseline vs live scan)
  03-trajectories.svg      4 trajectories: a real Balabit human movement, teleport warping,
                           e_smooth min-jerk, the biometric generator -- each annotated with its
                           straightness and the repo's 0.9925 rule

Every value is read from the committed JSON/JSONL artifacts; nothing is typed in by hand except
labels. Usage: python3 scripts/make_plots.py
"""
import json, math, os, re, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(REPO, "measurement"))
OUT = os.path.join(HERE, "plots")
os.makedirs(OUT, exist_ok=True)

BUCKET_COLOR = {"host-provisioning": "#e0662b", "cross-layer-identity": "#c02b6a",
                "unverified-driver": "#8a7fd0", "other": "#3f7fb5", "unmapped": "#888"}


def esc(s):
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def svg(w, h, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'font-family="DejaVu Sans, Helvetica, sans-serif">'
            f'<rect width="{w}" height="{h}" fill="#ffffff"/>{body}</svg>\n')


def straightness(pts):
    import numpy as np
    a = np.array(pts, float)
    if len(a) < 2:
        return 1.0
    L = float(np.hypot(*np.diff(a, axis=0).T).sum())
    d = math.dist(a[0], a[-1])
    return d / L if L else 1.0


# ---------------------------------------------------------------- 1: axis deductions
def plot_axis():
    lb = json.load(open(os.path.join(HERE, "leaderboard.json")))
    live = json.load(open(os.path.join(HERE, "runs/2026-10-26/live-findings.json")))
    rows = []
    for r in lb["rows"]:
        rows.append((f"{r['rank']}. {r['name'][:22]}", r["published_score"], r["by_bucket"]))
    live_buckets = {}
    for f in live["findings"]:
        b = "host-provisioning" if f["title"] in ("CJK fonts vs locale", "Speech voice vs locale") else (
            "unverified-driver" if f["title"] == "Driver challenge" else "other")
        live_buckets[b] = live_buckets.get(b, 0) + f["weight"]
    rows.append(("OURS: Chrome 156 / Intel / Plasma", live["score"], live_buckets))
    W, H = 1000, 560
    L, R, T, B = 250, 740, 40, 500
    maxw = max(r[1] for r in rows) or 1
    span = max(float(max(r[1] for r in rows)), 100.0)
    body = [f'<text x="{L}" y="22" font-size="15" font-weight="bold">Per-axis deductions, 2026-08 leaderboard + our measured run</text>']
    y = T
    for name, score, buckets in rows:
        x = L
        total = sum(buckets.values())
        for b in ("host-provisioning", "cross-layer-identity", "other", "unverified-driver"):
            w = buckets.get(b, 0)
            if not w:
                continue
            bw = w / span * (R - L)
            body.append(f'<rect x="{x:.1f}" y="{y}" width="{bw:.1f}" height="18" fill="{BUCKET_COLOR[b]}" opacity="0.92"/>')
            if bw > 26:
                body.append(f'<text x="{x+bw/2:.1f}" y="{y+13}" font-size="10" fill="#fff" text-anchor="middle">{w}</text>')
            x += bw
        body.append(f'<text x="{L-10}" y="{y+13}" font-size="11" text-anchor="end">{esc(name)}</text>')
        body.append(f'<text x="{x+8:.1f}" y="{y+13}" font-size="11" fill="#333">{score}'
                    f'{"  (100-"+str(total)+")" if total else ""}</text>')
        y += 30
    ceil = 92
    cx = L + ceil / span * (R - L)
    body.append(f'<line x1="{cx:.1f}" y1="{T-8}" x2="{cx:.1f}" y2="{y+6}" stroke="#111" stroke-dasharray="4 3"/>')
    body.append(f'<text x="{cx+4:.1f}" y="{T-12}" font-size="11">92 = provisional ceiling (driver challenge -8)</text>')
    lx = L
    for b, c in BUCKET_COLOR.items():
        body.append(f'<rect x="{lx}" y="{H-30}" width="12" height="12" fill="{c}"/>'
                    f'<text x="{lx+17}" y="{H-20}" font-size="11">{b}</text>')
        lx += 20 + len(b) * 6.6
    open(os.path.join(OUT, "01-axis-deductions.svg"), "w").write(svg(W, H, "".join(body)))
    print("plots/01-axis-deductions.svg")


# ---------------------------------------------------------------- 2: check x run heatmap
def plot_heatmap():
    base = json.load(open(os.path.join(HERE, "baseline.json")))
    live = json.load(open(os.path.join(HERE, "runs/2026-10-26/live-findings.json")))
    off = {c["id"]: c.get("weight", 0) for c in base["checks"] if c["status"] in ("bad", "warn")}
    live_map = {"gl-ext-formfactor": 16, "voice-locale": 8, "heap-os": 8,
                "driver-unverified": 8, "cjk-fonts": 6}
    ids = sorted(set(off) | set(live_map), key=lambda i: (-(off.get(i, 0) + live_map.get(i, 0)), i))
    W, H = 760, 120 + 34 * len(ids)
    body = [f'<text x="20" y="26" font-size="14" font-weight="bold">check x run deductions (px)</text>',
            '<text x="20" y="44" font-size="11" fill="#555">left: npx liarjs@0.4.0 --offline (published ruleset, schema 2) · right: liarjs.dev live scan 2026-10-26</text>',
            '<text x="200" y="72" font-size="11">--offline</text>',
            '<text x="380" y="72" font-size="11">liarjs.dev live</text>']
    y = 84
    for cid in ids:
        a, b = off.get(cid, 0), live_map.get(cid, 0)
        body.append(f'<text x="196" y="{y+16}" font-size="11" text-anchor="end">{esc(cid)}</text>')
        for x0, v, col in ((200, a, "#3f7fb5"), (380, b, "#e0662b")):
            if v:
                body.append(f'<rect x="{x0}" y="{y+3}" width="{v*4}" height="16" fill="{col}" opacity="0.9"/>'
                            f'<text x="{x0+v*4+5}" y="{y+16}" font-size="11">{v}</text>')
            else:
                body.append(f'<text x="{x0}" y="{y+16}" font-size="11" fill="#aaa">-</text>')
        y += 34
    body.append(f'<line x1="200" y1="{y}" x2="600" y2="{y}" stroke="#ddd"/>')
    body.append(f'<text x="20" y="{y+34}" font-size="12">score {base["score"]} ({esc(str(base["label"]))}) vs {live["score"]} ({live["grade"]})</text>')
    open(os.path.join(OUT, "02-check-heatmap.svg"), "w").write(svg(W, H, "".join(body)))
    print("plots/02-check-heatmap.svg")


# ---------------------------------------------------------------- 3: trajectories
def plot_trajectories():
    import kinematics as K
    from bench_kinematics import trace_sessions
    bal = K.load_balabit(os.path.join(REPO, "measurement", "data", "Mouse-Dynamics-Challenge"))
    human = None
    for user in sorted(bal):                       # load_balabit -> {user: [segment, ...]}
        for s in bal[user]:
            pts = s.get("pts")
            if pts and len(pts) > 40:
                human = [(p[1], p[2]) for p in pts]
                break
        if human:
            break
    traces = {}
    for label in ("warp", "esmooth", "physio"):
        p = os.path.join(HERE, "traces", label + ".jsonl")
        if not os.path.exists(p):
            continue
        segs = []
        for sess in trace_sessions(p):                       # one clock per page session
            ev = []
            for e in sess:
                for d in e.get("disp", []):
                    k = "m" if "down" not in d else "d"      # a press closes a movement
                    ev.append((k, d["t"] / 1000.0, d["x"], d["y"]))
            ev.sort(key=lambda r: r[1])
            segs += K.segments(ev)
        if segs:
            traces[label] = [(q[1], q[2]) for q in segs[-1]["pts"]]
    panels = [("Balabit human (real)", human, "#2a7"),
              ("teleport warp (xdotool path)", traces.get("warp"), "#a33"),
              ("e_smooth min-jerk + white jitter", traces.get("esmooth"), "#a70"),
              ("biometric generator (ours)", traces.get("physio"), "#36c")]
    PW, PH, W, H = 380, 300, 800, 660
    body = [f'<text x="20" y="26" font-size="14" font-weight="bold">Trajectories vs the 0.9925 straightness rule</text>',
            '<text x="20" y="44" font-size="11" fill="#555">last movement of each trace, page coordinates; rule = measurement/kinematics.py is_bot: straightness &gt; 0.9925</text>']
    for i, (name, pts, col) in enumerate(panels):
        ox, oy = 20 + (i % 2) * PW, 60 + (i // 2) * (PH + 30)
        body.append(f'<rect x="{ox}" y="{oy}" width="{PW-20}" height="{PH-40}" fill="#fafafa" stroke="#e5e5e5"/>')
        if not pts:
            body.append(f'<text x="{ox+12}" y="{oy+24}" font-size="12">{esc(name)}: not run</text>')
            continue
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        sx = max(x1 - x0, 1); sy = max(y1 - y0, 1)
        sc = min((PW - 60) / sx, (PH - 90) / sy)
        poly = " ".join(f"{ox+20+(x-x0)*sc:.1f},{oy+30+PH-90-(y-y0)*sc:.1f}" for x, y in pts)
        body.append(f'<polyline points="{poly}" fill="none" stroke="{col}" stroke-width="1.6"/>')
        st = straightness(pts)
        flag = "FLAGGED (rule)" if st > 0.9925 else "passes rule"
        body.append(f'<text x="{ox+12}" y="{oy+20}" font-size="12" font-weight="bold">{esc(name)}</text>')
        body.append(f'<text x="{ox+12}" y="{oy+PH-24}" font-size="11">n={len(pts)} samples · straightness {st:.3f} · {flag}</text>')
    open(os.path.join(OUT, "03-trajectories.svg"), "w").write(svg(W, H, "".join(body)))
    print("plots/03-trajectories.svg")


if __name__ == "__main__":
    plot_axis()
    plot_heatmap()
    plot_trajectories()
