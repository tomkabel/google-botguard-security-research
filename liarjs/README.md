# liarjs/ — external-oracle validation workspace

An isolated workspace for evaluating the SoK paper's §5.7 kinematic detectors and OS-level input
generators against **liarjs.dev**, a third-party, MIT-licensed browser-coherence oracle, and for
reconciling what that oracle actually ships against what it publishes.

Nothing in `measurement/attackers/` was modified or repointed: `measurement/attackers/common.py`
still restricts those drivers to `127.0.0.1`, and no script under `measurement/` names a remote host.

## Scope and limits (ethics amendment)

- **What is scanned.** Only our own local browser instance, launched by us on this machine. No
  third-party production service is targeted, no account or credential is used, no authentication or
  access-control boundary is crossed. liarjs.dev is a public self-scan benchmark: its own copy states
  "a browser gets a number here only if somebody opened liarjs.dev in it and kept the screenshot"
  (`data/leaderboard-2026-08.html`), and its `HUMAN CHALLENGE` control is offered to any visitor.
- **No bypass flags.** The scan URL was requested bare. `?debugSkipTz` (visible in the leaderboard's
  own row notes) was **not** used, and no query parameter other than the page itself was requested.
- **Remote runs.** Exactly one headed, human-supervised visit to `https://liarjs.dev/` on
  2026-10-26: one page load (which auto-runs the passive scan), one attempt to start the behavioural
  challenge via keyboard activation, no automated retry loop, no rate pressure, no parallel sessions.
- **Where the tuning happened.** All generator tuning, detector evaluation and false-positive work
  ran against `liarjs/local_replica.py` on `127.0.0.1` (loopback-only bind, deliberately).
- **What was not inspected.** The behavioural challenge's internals were not reverse-engineered: the
  production bundle was not deobfuscated, no private endpoint was probed. Only the public page,
  the published npm packages, and the public leaderboard/CLI/blog markup were read.

## Layout

| path | what it is |
|---|---|
| `rules.json` | every check id of `@liarjs/checks`, with axis, execution locus, compared surfaces and `source_file:line`, for both the published package and the mirror's default branch |
| `leaderboard.json` | the 12 rows of the 2026-08 leaderboard, each reconstructed from its stated deductions |
| `data/leaderboard-2026-08.html` | the committed snapshot both of the above are parsed from (fetched 2026-10-26) |
| `baseline.json` | `npx liarjs@0.4.0 --offline --json` on this host before any provisioning change |
| `generator.py` | biometric pointer generator (two-component velocity, 8–12 Hz tremor, overshoot + corrective hook, OU drift) and the XTest / uinput emitters |
| `local_replica.py` | loopback challenge replica; records `pointerrawupdate`, `pointermove`, `getCoalescedEvents()` samples and per-sample Δt |
| `traces/` | raw browser-side telemetry per label, plus planned-vs-delivered fidelity records |
| `runs/2026-10-26/` | the staged run: screenshots, the saved live DOM, the extracted findings |
| `scripts/` | the reproducible steps: rule extraction, leaderboard parse, baselines, fidelity, benchmark, plots, window reader |
| `plots/` | the three generated visualisations (dependency-free SVG) |

## Reproduce

```sh
cd liarjs
python3 scripts/build_rules.py          # rules.json from both rulesets (needs the two checkouts, see the script header)
python3 scripts/parse_leaderboard.py    # 12/12 exact score reconstructions
LIARJS_CHROME=/opt/google/chrome/chrome npx -y liarjs@0.4.0 --offline --json > baseline.json
python3 local_replica.py --port 8801 &  # loopback replica
python3 scripts/emit_baselines.py --moves 25 --labels esmooth --rate 100
python3 scripts/emit_baselines.py --moves 25 --labels physio  --rate 125
python3 scripts/injection_fidelity.py --moves 6 --rate 125
python3 scripts/injection_fidelity.py --label fid125 --reanalyze   # offline: recompute from the committed plan + trace
python3 scripts/bench_kinematics.py --labels warp esmooth physio
python3 scripts/make_plots.py
```

## Verified findings

1. **The published score formula is a plain clamp, and the CLI cannot reach the top tier.**
   `score = max(0, min(100, 100 - Σ weights of every check whose status is not ok/info))`
   (`packages/checks/src/verdict.ts:813-814`), with axes summed separately (`:816-820`), the passive
   automation axis capped at 25 whenever no automation check is `bad` (`:37-56`), and
   `driver-unverified` (−8) pushed unconditionally (`:805-811`). `applyDriverVerdict` — the only path
   that clears it — is exported (`packages/checks/src/index.ts:3`) and called **only from the package's
   own tests**: `grep -rn applyDriverVerdict` over the mirror finds no call site in `packages/cli/`.
2. **Six published counts describe three real rulesets.** Published `@liarjs/checks@0.4.0` contains
   **52** ids and the mirror's default branch **57** add()-ids plus 3 driver-challenge ids; `0.2.0`/`0.3.0`
   contain **40**; `0.1.0`/`0.1.1` contain **28**. So the npm description (52/20) matches the published
   package, the mirror root README (40 checks, 32+8, 19 probes) matches the *superseded* 0.2/0.3
   ruleset, `packages/cli/README.md` (53 checks, 45+8, 20 probes) matches nothing, and the site's
   `/cli/` page (66 total, 57 browser + 9 network) mixes the mirror's unreleased 57 with a network
   list that is 9 long where every published version declares 8.
3. **Eight check ids on the site's own `/cli/` table exist in no published version** —
   `canvas-roundtrip`, `webgl-readback`, `webgpu-arch`, `font-metric-clone`, `audio-lie`,
   `cpu-perf-tier`, `heap-platform`, `uach-ua-string`.
4. **Every leaderboard row reconstructs exactly** from its printed deductions under finding 1's
   formula, including the clamped floor row (`100 − 162 → 0`).
5. **The same host scores 70 offline and 54 live**, on two different rulesets — see the field note.
6. **`gl-ext-formfactor` fires on genuine hardware.** The check asserts desktop Intel/NVIDIA/AMD do
   not expose ASTC/ETC compressed-texture extensions through ANGLE; a real Intel UHD 620 on Mesa
   (Linux) exposes exactly those three, so 16 points are deducted from a browser with nothing spoofed.
   Reproduced twice, independently: `npx liarjs@0.4.0 --offline` (published ruleset) and the live
   liarjs.dev scan.
7. **The compositor, not the tool, sets the injection ceiling.** At 500 Hz of `XTestFakeMotionEvent`
   the pointer delivered only **8–16 %** of the planned displacement (median endpoint error 664 px, 505 px before the viewport-offset correction);
   at 125 Hz delivery is **1.00 coverage** with the trajectory shape preserved (planned straightness
   0.877 → delivered 0.882). The raw 122 px endpoint gap is a constant window-to-viewport
   offset (36.5, 117.5 px), i.e. a coordinate-space difference: removed, the median endpoint error is
   0.7 px. The runs did not record the viewport origin, so that offset is estimated from the movements'
   start points (`scripts/injection_fidelity.py`); an exact figure needs a re-recording that logs it.
8. **`/dev/uinput` is writable but inert here.** `/dev/uinput` carries an ACL granting `notroot` rw,
   the device node is created successfully, and the pointer does not move under KWin − recorded in
   `scripts/calibrate_injection.py`'s path; XTest/Xwayland is the working OS-level channel on this host.
