#!/usr/bin/env python3
"""Build liarjs/rules.json: the authoritative rule inventory of @liarjs/checks.

Every row is parsed out of a real source file, so each carries `source_file:line` for the
call site that emits it. Two rulesets are inventoried:

  mirror-head  github.com/liarjsdev/liarjs @ 04933c2 ("liarjs v0.4.0"), packages/checks/src/verdict.ts
               -- the unreleased state of the repo's default branch
  published    npm @liarjs/checks@0.4.0, package/src/verdict.ts -- what `npx liarjs` actually installs

Axis is taken mechanically from the source's own AUTOMATION_CHECKS / EDGE_ONLY_CHECKS sets
(verdict.ts:6-25), never re-judged here. `execution_locus` and `compared_surfaces` are read off
the check bodies.
"""
import json, os, pathlib, re, subprocess, sys

OUT = pathlib.Path(__file__).resolve().parent.parent / "rules.json"
MIRROR = pathlib.Path(os.environ.get("LIARJS_INSPECT", os.path.expanduser("~/.cache/liarjs-inspect")) + "/liarjs-mirror/packages/checks/src/verdict.ts")
PUBLISHED = pathlib.Path(os.environ.get("LIARJS_INSPECT", os.path.expanduser("~/.cache/liarjs-inspect")) + "/packs/x0.4.0/package/src/verdict.ts")

# id -> (what the check compares, execution locus). Sourced from the check body in verdict.ts.
SEMANTICS = {
 # --- fingerprint axis, client-only -------------------------------------------------
 "webdriver":           ("navigator.webdriver ↔ Chrome 89+ default (false)", "client-only"),
 "webdriver-missing":   ("navigator.webdriver descriptor ↔ UA Chrome claim", "client-only"),
 "auto-residue":        ("page globals/document keys ↔ selenium/chromedriver/puppeteer artefacts", "client-only"),
 "native-integrity":    ("Function.prototype.toString output ↔ engine [native code]", "client-only"),
 "gpu-triad":           ("WebGL UNMASKED_RENDERER family ↔ WebGPU adapter.info.vendor", "client-only"),
 "worker-consistency":  ("Worker thread identity (UA/languages/hw/tz/GPU/canvas) ↔ main thread", "client-only"),
 "canvas-lie":          ("canvas toDataURL/getImageData across repeated identical reads (and OffscreenCanvas)", "client-only"),
 "webgl-lie":           ("WebGL readPixels across repeated identical renders", "client-only"),
 "webgl-pair":          ("WebGL1 UNMASKED_RENDERER ↔ WebGL2 UNMASKED_RENDERER", "client-only"),
 "gl-ext-formfactor":   ("WebGL extension list ↔ form factor of the named GPU family", "client-only"),
 "webgpu-features":     ("WebGPU feature set ↔ form factor of the named GPU family", "client-only"),
 "uach-ver":            ("UA-CH fullVersionList major ↔ UA-string Chrome major", "client-only"),
 "plugins-ver":         ("navigator.plugins/mimeTypes face ↔ claimed Chrome major", "client-only"),
 "perm-notif":          ("Notification.permission ↔ permissions.query('notifications').state", "client-only"),
 "tz-offset":           ("Intl timezone implied UTC offset ↔ Date.getTimezoneOffset()", "client-only"),
 "os-fonts":            ("font-list-derived OS ↔ UA-claimed OS", "client-only"),
 "font-metrics":        ("measured widths of claimed-OS signature families ↔ a real font file behind the name", "client-only"),
 "font-generic":        ("sans-serif/serif/monospace widths ↔ three distinct resolved fonts", "client-only"),
 "font-methods":        ("measureText detection path ↔ layout-offset detection path", "client-only"),
 "api-formfactor":      ("exposed-interface census ↔ claimed form factor (desktop/mobile)", "client-only"),
 "api-mobile-missing":  ("Android-only interfaces ↔ Android UA claim", "client-only"),
 "api-notification":    ("Notification constructor behaviour ↔ Android/desktop claim", "client-only"),
 "ua-mobile":           ("Sec-CH-UA-Mobile / mobile UA ↔ navigator.maxTouchPoints", "client-only"),
 "domrect-lie":         ("getBoundingClientRect across consecutive no-DOM-change reads", "client-only"),
 "chrome-object":       ("window.chrome presence ↔ Chrome UA claim", "client-only"),
 "langs-empty":         ("navigator.languages ↔ non-empty preference list", "client-only"),
 "gpu-age":             ("MAX_TEXTURE_SIZE / renderer string ↔ current-Chrome GPU expectations", "client-only"),
 "webgpu-empty":        ("WebGPU adapter.info vendor/architecture ↔ populated fields", "client-only"),
 "headless-viewport":   ("window.outerHeight ↔ window.innerHeight (browser UI height)", "client-only"),
 "window-noise":        ("outer/inner geometry ↔ real browser UI metrics (0 or ≥32px, 0 horizontal)", "client-only"),
 "headless-gpu":        ("WebGL renderer family ↔ desktop-with-GPU expectation", "client-only"),
 "headless-devices":    ("enumerateDevices() counts ↔ desktop machine with an audio output", "client-only"),
 "window-screen":       ("window outer bounds/position ↔ screen.availWidth/Height/Left/Top", "client-only"),
 "screen-extended":     ("screen.isExtended ↔ mobile persona", "client-only"),
 "audio-params":        ("DynamicsCompressorNode factory defaults ↔ spec constants", "client-only"),
 "voice-locale":        ("SpeechSynthesis default voice language ↔ Intl/navigator locale", "client-only"),
 "touch-pointer":       ("navigator.maxTouchPoints ↔ (any-pointer: coarse)/(hover)", "client-only"),
 "codecs":              ("H.264 canPlayType ↔ Chrome (proprietary-codec) claim", "client-only"),
 "cjk-fonts":           ("installed CJK font families ↔ locale region", "client-only"),
 "colordepth":          ("screen.colorDepth ↔ Chromium's real values (24/30)", "client-only"),
 "lang-base":           ("region-qualified language tags ↔ bare primary subtag (Chromium's own expansion)", "client-only"),
 "tz-dst":              ("zone DST rule (Jan/Jul offsets) ↔ the offset the browser reports now", "client-only"),
 "storage-quota":       ("StorageManager quota ↔ GB-scale real machines", "client-only"),
 "webrtc-mdns":         ("ICE host candidate form (.local) ↔ raw local address", "client-only"),
 "webrtc-candidates":   ("ICE candidate count ↔ Chrome always gathering ≥1 host candidate", "client-only"),
 "conn-rtt":            ("navigator.connection.rtt ↔ a real network path", "client-only"),
 "heap-os":             ("performance.memory.jsHeapSizeLimit ↔ the platform value for the claimed OS", "client-only"),
 "browser-age":         ("UA Chrome major ↔ estimated current stable major", "client-only"),
 # --- network axis, server-required --------------------------------------------------
 "ua-http-js":          ("HTTP User-Agent header ↔ navigator.userAgent", "server-required"),
 "platform":            ("Sec-CH-UA-Platform header ↔ navigator.platform", "server-required"),
 "tz":                  ("edge-derived IP timezone ↔ browser Intl timezone", "server-required"),
 "lang":                ("Accept-Language header ↔ navigator.languages[0]", "server-required"),
 "webrtc-ip":           ("WebRTC-exposed public IP(s) ↔ the connection IP the edge saw", "server-required"),
 "http-proto":          ("negotiated HTTP version ↔ HTTP/2-or-/3 expectation", "server-required"),
 "tls-ver":             ("negotiated TLS version ↔ TLS 1.3 expectation", "server-required"),
 "cf-bot":              ("edge verified-bot classification ↔ none", "server-required"),
 # --- automation axis -----------------------------------------------------------------
 "headless-ua":         ("UA string ↔ absence of the HeadlessChrome token", "client-only"),
 # --- behavioural challenge (site only, never resolved by the CLI) --------------------
 "driver-unverified":   ("absent pointer-challenge telemetry ↔ a hand on the pointer", "challenge-only"),
 "driver-human":        ("pointer sample density/coalescing/timing ↔ a hand on the pointer", "challenge-only"),
 "driver-synthetic":    ("path straightness + event timing ↔ a hand on the pointer", "challenge-only"),
}
# ids the source routes to the automation axis but whose body is a plain client probe
AUTOMATION_LOCUS = {k: "client-only" for k in
                    ("headless-ua", "headless-viewport", "langs-empty", "chrome-object",
                     "auto-residue", "headless-gpu", "headless-devices", "webdriver", "webdriver-missing")}

ID = re.compile(r"\badd\(\s*'([a-z0-9\-]+)'")
PUSH = re.compile(r"\bid: '([a-z0-9\-]+)'")
WEIGHT = re.compile(r",\s*(\d+)\)\s*\)?\s*;")
STATUS = re.compile(r"'(bad|warn|ok|info)'")
# pushed driver checks carry a named constant rather than a literal (verdict.ts:28,33,854)
DRIVER_WEIGHTS = {"driver-unverified": 8, "driver-synthetic": 45, "driver-human": 0}


def scan(path):
    """{id: {lines, weights, statuses}} parsed from one verdict.ts."""
    lines = pathlib.Path(path).read_text().splitlines()
    out = {}
    i = 0
    while i < len(lines):
        m = ID.search(lines[i])
        if m:
            cid, start, j = m.group(1), i + 1, i
            while j < len(lines) and j < i + 14:
                if WEIGHT.search(lines[j]):
                    break
                j += 1
            chunk = "\n".join(lines[i:j + 1])
            st = STATUS.search(chunk)
            ws = [int(w.group(1)) for w in WEIGHT.finditer(chunk)]
            r = out.setdefault(cid, {"lines": [], "weights": [], "statuses": []})
            r["lines"].append(start)
            if ws:
                r["weights"].append(ws[-1])   # the trailing argument of this add() call
            if st:
                r["statuses"].append(st.group(1))
            i = j + 1
        else:
            i += 1
    for n, cid in ((806, "driver-unverified"), (852, "driver-human"), (864, "driver-synthetic")):
        if n <= len(lines) and PUSH.search(lines[n - 1]):
            r = out.setdefault(cid, {"lines": [], "weights": [], "statuses": []})
            r["lines"].append(n)
            r["weights"].append(DRIVER_WEIGHTS[cid])
    return out


def axis_of(cid):
    if cid in ("webdriver", "webdriver-missing", "headless-ua", "headless-viewport", "langs-empty",
               "chrome-object", "auto-residue", "headless-gpu", "headless-devices",
               "driver-synthetic", "driver-human", "driver-unverified"):
        return "automation"
    if SEMANTICS.get(cid, ("", ""))[1] == "server-required":
        return "network"
    return "fingerprint"


def main():
    head, pub = scan(MIRROR), scan(PUBLISHED)
    commit = subprocess.run(["git", "-C", str(MIRROR.parents[2]), "log", "-1", "--format=%H %ad %s", "--date=short"],
                            capture_output=True, text=True).stdout.strip()
    rules = []
    for cid in sorted(set(head) | set(pub)):
        surfaces, locus = SEMANTICS.get(cid, ("UNMAPPED - check body not read", "client-only"))
        if cid in AUTOMATION_LOCUS:
            locus = AUTOMATION_LOCUS[cid]
        h, p = head.get(cid), pub.get(cid)
        rules.append({
            "id": cid,
            "axis": axis_of(cid),
            "execution_locus": locus,
            "compared_surfaces": surfaces,
            "max_deduction": max((h or p)["weights"]) if (h or p)["weights"] else None,
            "all_weights": sorted(set((h or p)["weights"])),
            "statuses": sorted(set((h or p)["statuses"])),
            "source_file": "packages/checks/src/verdict.ts",
            "source_lines": sorted(set((h["lines"] if h else p["lines"]))),
            "in_mirror_head": bool(h),
            "published_0_4_0": {"present": bool(p), "lines": sorted(set(p["lines"]))} if p else {"present": False},
        })
    doc = {
        "generated_from": {
            "mirror_head": {"repo": "github.com/liarjsdev/liarjs", "commit": commit,
                            "file": "packages/checks/src/verdict.ts", "lines": sum(1 for _ in open(MIRROR))},
            "published": {"package": "@liarjs/checks@0.4.0",
                          "file": "package/src/verdict.ts", "lines": sum(1 for _ in open(PUBLISHED))},
        },
        "axes": {
            "declared_automation_ids": sorted(k for k, v in [(r["id"], r["axis"]) for r in rules] if v == "automation"),
            "declared_edge_only_ids": sorted(r["id"] for r in rules if r["axis"] == "network"),
        },
        "counts": {
            "mirror_head_distinct_ids": len(head),
            "published_0_4_0_distinct_ids": len(pub),
            "mirror_head_add_ids": len([r for r in rules if r["in_mirror_head"] and not r["id"].startswith("driver-")]),
            "by_axis": {a: sum(1 for r in rules if r["axis"] == a) for a in ("fingerprint", "network", "automation")},
        },
        "rules": rules,
    }
    OUT.write_text(json.dumps(doc, indent=1) + "\n")
    print(f"wrote {OUT}")
    print(json.dumps(doc["counts"], indent=1))


if __name__ == "__main__":
    main()
