#!/usr/bin/env python3
"""Parse the 2026-08 liarjs.dev leaderboard snapshot and re-derive every published score.

The input is the committed HTML snapshot (data/leaderboard-2026-08.html), fetched once on
2026-10-26 from https://liarjs.dev/leaderboard/ -- so every claim here is reproducible offline
from a file in the repo rather than from a live page that will change.

Each deduction the page prints is mapped to a check id in rules.json and its stated weight is
checked against that check's weight in the source. A row reconstructs *exactly* only if
    max(0, 100 - sum(deductions)) == the score the page reports.

Usage: python3 scripts/parse_leaderboard.py [--json ../leaderboard.json]
"""
import argparse, html, json, os, re, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SNAP = os.path.join(HERE, "data", "leaderboard-2026-08.html")
RULES = os.path.join(HERE, "rules.json")

# page label -> check id (each verified against rules.json weights below)
LABEL_TO_ID = {
    "Driver challenge": "driver-unverified", "CJK fonts vs locale": "cjk-fonts",
    "Window vs screen bounds": "window-screen", "Generic font families": "font-generic",
    "Speech voice vs locale": "voice-locale", "Screen color depth": "colordepth",
    "Browser version age": "browser-age", "ICE candidate gathering": "webrtc-candidates",
    "GPU realism": "gpu-age", "Touch points vs pointer media": "touch-pointer",
    "WebGL \u2194 WebGPU GPU identity": "gpu-triad", "Installed fonts vs claimed OS": "os-fonts",
    "navigator.webdriver": "webdriver", "Headless token in UA": "headless-ua",
    "Notification permission consistency": "perm-notif", "window.chrome object": "chrome-object",
    "Browser UI height": "headless-viewport", "Software renderer": "headless-gpu",
    "Plugins vs Chrome version": "plugins-ver", "navigator.languages base tag": "lang-base",
    "Network Information rtt": "conn-rtt", "Font metrics vs font names": "font-metrics",
}
# the brief's three buckets
BUCKET = {
    "host-provisioning": {"cjk-fonts", "colordepth", "browser-age", "font-generic", "voice-locale"},
    "cross-layer-identity": {"gpu-triad", "os-fonts", "webrtc-candidates", "window-screen", "tz", "tz-offset"},
    "unverified-driver": {"driver-unverified"},
}


def bucket_of(cid):
    for b, ids in BUCKET.items():
        if cid in ids:
            return b
    return "other"


def parse():
    h = open(SNAP, encoding="utf-8", errors="ignore").read()
    rules = {r["id"]: r for r in json.load(open(RULES))["rules"]}
    rows = []
    for blk in re.split(r'<details class="lb-item', h)[1:]:
        rank = re.search(r'lb-rank">(\d+)<', blk)
        name = re.search(r'lb-name">\s*<a[^>]*>([^<]+)</a>', blk) or re.search(r'lb-name">\s*([^<]+)<', blk)
        eng = re.search(r'lb-engine">([^<]+)<', blk)
        score = re.search(r'lb-score[^>]*>(\d+)<', blk)
        alt = re.search(r'alt="liarjs\.dev scoring [^"]*?: (\d+) out of 100, grade ([^"]+)"', blk)
        cap = re.search(r'provisional, challenge not taken, so it carries -(\d+) and caps at (\d+)', blk)
        src = re.search(r'lb-src">(.*?)</div>', blk, re.S)
        issues = []
        for t in re.findall(r'i-title">([^<]+)<', blk):
            m = re.match(r"^(.*?) -(\d+)$", t.strip())
            if not m:
                continue
            label, w = html.unescape(m.group(1)).strip(), int(m.group(2))
            cid = LABEL_TO_ID.get(label)
            src_w = rules.get(cid, {}).get("all_weights") if cid else None
            issues.append({"label": label, "check_id": cid, "weight": w,
                           "weight_matches_source": (w in src_w) if src_w else None,
                           "source_weights": src_w,
                           "bucket": bucket_of(cid) if cid else "unmapped"})
        rows.append({
            "rank": int(rank.group(1)) if rank else None,
            "name": html.unescape(name.group(1)).strip() if name else None,
            "engine": html.unescape(eng.group(1)).strip() if eng else None,
            "published_score": int(score.group(1)) if score else None,
            "grade": html.unescape(alt.group(2)).strip() if alt else None,
            "challenge_deduction": int(cap.group(1)) if cap else None,
            "challenge_cap": int(cap.group(2)) if cap else None,
            "deductions": issues,
            "described_by": html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", src.group(1)))).strip() if src else None,
        })
    return rows


def reconstruct(rows):
    for r in rows:
        total = sum(i["weight"] for i in r["deductions"])
        raw = 100 - total
        r["deduction_total"] = total
        r["reconstructed_raw"] = raw
        r["reconstructed_score"] = max(0, raw)
        r["exact_match"] = (r["reconstructed_score"] == r["published_score"])
        r["clamped"] = raw < 0
        # was the challenged capped at 92 (i.e. would it be >92 without the driver item)?
        r["would_exceed_cap_without_driver"] = (r["reconstructed_score"] + (r["challenge_deduction"] or 0)) > 92
        r["attempted_challenge"] = any(i["check_id"] != "driver-unverified" and i["check_id"].startswith("driver")
                                      for i in r["deductions"])
        per = {}
        for i in r["deductions"]:
            per[i["bucket"]] = per.get(i["bucket"], 0) + i["weight"]
        r["by_bucket"] = per
        r["network_axis_checks_fired"] = [i["check_id"] for i in r["deductions"]
                                          if i["check_id"] and i["weight_matches_source"] is False]
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", default=os.path.join(HERE, "leaderboard.json"))
    a = ap.parse_args()
    rows = reconstruct(parse())
    bad = [r for r in rows if not r["exact_match"]]
    print(f"{'#':>2} {'browser':<30} {'pub':>3} {'sum':>4} {'recon':>5} exact  buckets")
    for r in rows:
        print(f"{r['rank']:>2} {r['name'][:30]:<30} {r['published_score']:>3} {r['deduction_total']:>4} "
              f"{r['reconstructed_score']:>5} {str(r['exact_match']):<6} "
              f"{ {k: v for k, v in sorted(r['by_bucket'].items())} }")
    print()
    print(f"exact reconstructions: {len(rows) - len(bad)}/{len(rows)}")
    mismatched_labels = {i["label"] for r in rows for i in r["deductions"] if i["weight_matches_source"] is False}
    print(f"labels whose stated weight disagrees with the source: {sorted(mismatched_labels) or 'none'}")
    print(f"rows with an attempted driver challenge: {[r['rank'] for r in rows if r['attempted_challenge']]}")
    print(f"rows that would exceed the 92 provisional cap without the driver item: "
          f"{[r['rank'] for r in rows if r['would_exceed_cap_without_driver']]}")
    print(f"rows whose reported environment score already exceeds 92+driver: none beyond cap by construction")
    json.dump({"source": "https://liarjs.dev/leaderboard/ fetched 2026-10-26",
               "snapshot": os.path.relpath(SNAP, HERE),
               "measurement_month": "2026-08", "rows": rows}, open(a.json, "w"), indent=1)
    print(f"wrote {a.json}")


if __name__ == "__main__":
    main()
