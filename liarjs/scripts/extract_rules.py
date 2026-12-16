#!/usr/bin/env python3
"""Static rule inventory extractor for @liarjs/checks.

Parses `add(...)` calls and the pushed driver checks out of verdict.ts, recording
id, status, weight, axis and the exact source line, so every row of liarjs/rules.json
is traceable to source. No network, no obfuscated endpoints.
"""
import json, os, re, sys, pathlib

SRC = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else
                   os.environ.get("LIARJS_INSPECT", os.path.expanduser("~/.cache/liarjs-inspect")) + "/liarjs-mirror/packages/checks/src/verdict.ts")
lines = SRC.read_text().splitlines()

EDGE_ONLY = ['ua-http-js','platform','tz','lang','webrtc-ip','http-proto','tls-ver','cf-bot']
AUTOMATION = ['webdriver','webdriver-missing','headless-ua','headless-viewport','langs-empty',
              'chrome-object','auto-residue','headless-gpu','headless-devices','driver-synthetic',
              'driver-human','driver-unverified']

def axis_of(cid):
    if cid in AUTOMATION: return 'automation'
    if cid in EDGE_ONLY:  return 'network'
    return 'fingerprint'

# --- static scan for add( 'id' , ... , weight ) ---------------------------------
add_re = re.compile(r"\badd\(\s*'([a-z0-9\-]+)'")
weight_re = re.compile(r",\s*(\d+)\)\s*;?\s*$")
status_re = re.compile(r"'(bad|warn|ok|info)'")
records = []
i = 0
while i < len(lines):
    m = add_re.search(lines[i])
    if m:
        cid = m.group(1); start = i + 1
        chunk, j = [], i
        while j < len(lines) and j < i + 8:
            chunk.append(lines[j])
            if weight_re.search(lines[j]): break
            j += 1
        joined = "\n".join(chunk)
        st = status_re.search(joined)
        w  = weight_re.search(lines[j]) if j < len(lines) else None
        records.append(dict(id=cid, status=st.group(1) if st else None,
                            weight=int(w.group(1)) if w else None, line=start))
        i = j + 1
    else:
        i += 1

# --- the three pushed driver checks ----------------------------------------------
for ln, cid, st in ((806,'driver-unverified','warn'), (852,'driver-human','ok'), (864,'driver-synthetic','bad')):
    records.append(dict(id=cid, status=st, weight=None, line=ln,
                        pushed=True, note=lines[ln-1].strip()))

by_id = {}
for r in records:
    by_id.setdefault(r['id'], []).append(r)

weights = {'driver-unverified': 8, 'driver-synthetic': 45, 'driver-human': 0}
out = []
for cid in sorted(by_id):
    rs = by_id[cid]
    ws = sorted({r['weight'] for r in rs if r['weight'] is not None})
    if not ws and cid in weights: ws = [weights[cid]]
    out.append(dict(
        id=cid, axis=axis_of(cid),
        max_deduction=max(ws) if ws else None,
        all_weights=ws,
        statuses=sorted({r['status'] for r in rs if r['status']}),
        n_call_sites=len(rs),
        source_file="packages/checks/src/verdict.ts",
        source_lines=sorted({r['line'] for r in rs}),
    ))

print(json.dumps(dict(source=str(SRC), commit=None, n_distinct_ids=len(out),
                      edge_only_declared=EDGE_ONLY, automation_declared=AUTOMATION, rules=out),
                 indent=1))
