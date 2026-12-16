#!/usr/bin/env python3
"""Read a Chrome window's text without CDP: screenshot -> preprocess -> OCR.

The staged run must not touch DevTools (the whole point of Axis C is OS-level input and an
unmodified browser), and this session has no vision model, so the read-out path is
`import -window` + ImageMagick preprocessing + tesseract with word boxes. That also yields the
pixel coordinates needed to click a control with XTest.

Usage:
  python3 scripts/read_window.py --name liarjs --out runs/2026-10-26/01-scan.png [--grep score,grade]
"""
import argparse, csv, os, re, subprocess, sys

TESSDATA = os.path.expanduser("~/.local/share/tessdata")


def window_id(name):
    out = subprocess.run(["xdotool", "search", "--name", name], capture_output=True, text=True).stdout.split()
    if not out:
        raise SystemExit(f"no window matching {name!r}")
    return out[-1]


def geometry(wid):
    g = {}
    for l in subprocess.run(["xdotool", "getwindowgeometry", "--shell", wid],
                            capture_output=True, text=True).stdout.split("\n"):
        if "=" in l:
            k, v = l.split("=", 1)
            g[k] = int(v)
    return g


def read(wid, png, scale=2):
    """Screenshot the window, OCR it, return (text, [(word, x, y, w, h)] in image coords)."""
    subprocess.run(["import", "-window", wid, png], check=True)
    pre = png.replace(".png", ".pre.png")
    subprocess.run(["magick", png, "-colorspace", "Gray", "-negate", "-resize", f"{scale*100}%",
                    "-contrast-stretch", "2%x2%", pre], check=True)
    base = png.replace(".png", "")
    env = dict(os.environ, TESSDATA_PREFIX=TESSDATA)
    subprocess.run(["tesseract", pre, base, "--psm", "6", "tsv"], check=True,
                   env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    rows = list(csv.DictReader(open(base + ".tsv"), delimiter="\t", quoting=csv.QUOTE_NONE))
    words, lines = [], {}
    for r in rows:
        t = (r.get("text") or "").strip()
        if not t:
            continue
        x, y, w, h = (int(r["left"]) // scale, int(r["top"]) // scale,
                      int(r["width"]) // scale, int(r["height"]) // scale)
        words.append((t, x, y, w, h))
        lines.setdefault((int(r["top"]) // scale) // 12, []).append((x, t))
    text = "\n".join(" ".join(t for _, t in sorted(v)) for _, v in sorted(lines.items()))
    return text, words


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", default="liarjs")
    ap.add_argument("--out", required=True)
    ap.add_argument("--grep", default=None, help="comma-separated words to locate with coordinates")
    ap.add_argument("--tail", type=int, default=60)
    a = ap.parse_args()
    wid = window_id(a.name)
    g = geometry(wid)
    text, words = read(wid, a.out)
    print(f"window {wid} at {g['X']},{g['Y']} {g['WIDTH']}x{g['HEIGHT']}  -> {a.out}")
    print("=" * 78)
    print("\n".join(text.split("\n")[-a.tail:]))
    if a.grep:
        print("=" * 78)
        for t, x, y, w, h in words:
            if any(k.lower() in t.lower() for k in a.grep.split(",")):
                print(f"  '{t}' screen=({g['X']+x},{g['Y']+y}) size {w}x{h} center=({g['X']+x+w//2},{g['Y']+y+h//2})")


if __name__ == "__main__":
    main()
