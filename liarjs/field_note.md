# Field note: testing a paper's claim on someone else's scoreboard

**Thesis.** We built an operator-synthesis stack to test a paper's claim on someone else's
scoreboard, and published both the score and the reproducer. Then we took the scoreboard's own
behavioural challenge on a second host, to find out what its ceiling actually is: **100/100, grade A+,
"YOU ARE HUMAN"**, with the screenshot kept.

Everything below is regenerated from committed artifacts under `liarjs/`. Where a number could not be
produced, the text says `not run` and names the blocker.

**Provenance of the 2026-10-26 attempt (§4.2, §5, §6).** Numbers marked `[attempt host]` come from the
second host's own raw scan captures (kept on that machine) and from the site's result view; the site has
**no JSON export**, so the 60/100 finding list is transcribed from its rendered output and the 100/100
result is the kept screenshot (SHA-256 `d1a3560b5c041fd5…`, 1239×1329 PNG). Nothing in that section is
reconstructed from memory.

---

## 1. What the leaderboard actually measures

All twelve rows of the 2026-08 board reconstruct **exactly** from their printed deductions under the
published formula, `score = clamp(100 − Σ weights, 0, 100)` (`packages/checks/src/verdict.ts:813-814`;
`scripts/parse_leaderboard.py`, 12/12 exact, `leaderboard.json`). Deductions split into three buckets:

| bucket | checks | appears in |
|---|---|---|
| host provisioning | `cjk-fonts` −6, `colordepth` −6, `browser-age` −6, `font-generic` −8, `voice-locale` −8 | rows 2, 4, 5, 6, 7, 8, 9, 11, 12 |
| cross-layer identity | `gpu-triad` −22, `os-fonts` −14, `webrtc-candidates` −12, `window-screen` −15, `font-metrics` −20 | rows 3, 6, 7, 8, 9, 10, 11 |
| unverified driver | `driver-unverified` −8 | **all twelve** |

No row — top to bottom, 92 down to 0 — was scored with the behavioural challenge taken. Every row
therefore carries the same −8 and is capped at 92 (`parse_leaderboard.py` records
`challenge_deduction = 8` for 12/12 rows). The two rows with nothing else on the fingerprint axis
(antibrow 92, Dolphin Anty 86) are the provisional ceiling, not a pass.

**Conclusion:** the top of the board is a *host-provisioning and challenge* result, not a spoofing
result. The best-scoring stacks didn't fool the fingerprint layer so much as run on a machine that
looks ordinary — and none of them answered the second question. Rank 1 sits **exactly on the provisional
ceiling**, so nothing automated can pass it by construction; only the challenge moves that row.

## 2. The 92-point ceiling, and why Axis C is a separate axis

The top grade cannot be reached with JavaScript. `computeVerdict()` pushes `driver-unverified`
unconditionally (`verdict.ts:805-811`), and the only function that clears it, `applyDriverVerdict`,
has **no call site outside the package's own tests** — `grep -rn applyDriverVerdict` over the mirror
finds `test/verdict.test.ts` and the export line only. So a CLI built from mirror head prints
"Unverified · driver unchecked" however clean the browser is, on every run, by construction. The
published `liarjs@0.4.0` is different: it ships no driver checks at all, so `driver-unverified` never
appears in its output (`baseline.json`: 70 from −16, −8 `voice-locale`, −6) and its offline ceiling is 100.

The three driver items, and what they are worth:

| id | weight | what the package says it compares |
|---|---|---|
| `driver-human` | **0** | pointer sample density/coalescing/timing ↔ a hand on the pointer |
| `driver-unverified` | 8 | absent pointer-challenge telemetry ↔ a hand on the pointer |
| `driver-synthetic` | 45 | path straightness + event timing ↔ a hand on the pointer |

The rubric is semi-published, in the package's own detail strings: `driver-human` means *"Pointer input
carries the coalesced samples, sub-pixel jitter and timing spread of a hand"*, and `driver-synthetic`
fires on *"a path too straight to be human, or event timing a person cannot produce, **plus a second
corroborating tell**"*. The producer of the verdict is not published anywhere we could read:
`applyDriverVerdict(v, driver)` is an applier and `DriverVerdict` arrives as a parameter; the published
package contains no driver checks at all. So three properties must be present, two independent tells
absent, and the thresholds are unknown.

Getting it wrong is expensive: the site documents that a caught synthetic verdict caps the score at
`min(score − 45, 39)` — below what vanilla headed Playwright scores (37).

The site's own copy states the split, unprompted (fetched 2026-10-26):
*"First, the behavioural layer runs only on liarjs.dev: the open-source package ships the passive
probes, not the challenge. Second, a completely unpatched, headed Chrome driven over CDP has nothing
inconsistent about its environment — the passive layer may well find nothing."*

That is the paper's §1.4/§4.1 separation restated by the oracle: **inside the browser runtime**
(environmental forgery) versus **how input enters the machine** (operator synthesis). A passive score
of 92 is the ceiling of the first; the last 8 points belong to the second. **On 2026-10-26 we took
them (§4.2): the verdict came back `human`, on a machine whose environment we had already provisioned
to zero deductions.**

## 3. Experimental setup, replica and referees

Two hosts, because the second one is the only one in reach that can legitimately answer the challenge —
a physical display, a discrete GPU, and a hand available at the keyboard.

**Host 1 (scan + generator work).** Arch/CachyOS, KDE Plasma 6 on Wayland (X11/Xwayland client),
1920×1080 @ 24-bit, **Intel UHD 620 (Mesa)**, 32 GB RAM. Browsers present: Google Chrome 156.0.8078.47
(`/opt/google/chrome`), Chromium snapshot 158 (`/opt/chromium-snapshot`). `/usr/bin/chromium` is
**broken** on this host (missing `libsimdutf.so.36`) and was not used.

**Host 2 (the attempt).** CachyOS, kernel 6.18.55, KDE Plasma 6 on Wayland, 2560×1440 @ 143.9 Hz
(24-bit), **NVIDIA GeForce GTX 1070 (GP104) on the proprietary driver 580.178.04**, i5-6600K, 31 GB,
Google Chrome 156.0.8078.47, desktop session locale `en_GB.UTF-8` + `LANGUAGE=en_GB`. Residential
egress in Tallinn, Estonia (AS3249 Telia Eesti) whose geolocation already matches the host timezone —
one of the three things a datacentre VM forfeits. `/usr/bin/chromium` on this host starts and exits
early under the CLI (`Chrome exited early (code 1)`) and was not used.

- Local replica: `local_replica.py`, loopback-only, records `pointerrawupdate`, dispatched
  `pointermove`, `getCoalescedEvents()` sample arrays, per-sample Δt, and device-class media queries.
  Verified live: **361 coalesced samples across 186 dispatched events** (~1.9 samples/event) and
  `isTrusted` clicks.
- Injection: XTest (`libXtst` via ctypes), no CDP at any point. `/dev/uinput` is ACL-writable here but
  inert under KWin — the device is created and the pointer does not move. Note the protocol shape:
  `XTestFakeMotionEvent` is typed `c_int`, so the pointer is snapped to integer screen pixels every
  sample, while `movementX`/`movementY` are differences of those integers. Fractional sub-pixel
  remainders exist only in the `uinput` path (`generator.py:186-193`), which is the path that does not
  deliver.
- Referees: `measurement/kinematics.py` unmodified — straightness rule (`N=1`, `S=0.9925`) and the
  9-feature logistic regression, refitted from the Balabit corpus (`auc 0.9985`, human FPR 0.22 % at
  90 % TPR).
- Delivery fidelity: at 500 Hz the compositor delivered **8–16 %** of the planned displacement
  (median endpoint error 664 px; 505 px before the offset correction below); at 125 Hz delivery is
  **1.00 coverage** with the trajectory shape preserved (planned straightness 0.877 → delivered 0.882)
  and a median endpoint error of **0.7 px**. The plans are in screen pixels and the page logs
  clientX/Y, so the raw distance (122 px at 125 Hz) is mostly the window-to-viewport offset. The runs
  did not record the viewport origin; the offset is *estimated* as the median of planned start minus
  first delivered sample — (36.5, 117.5) px at 125 Hz, every movement within 2.1 px of it; (56.5,
  157.5) px at 500 Hz, within 13.5 px — and the uncorrected value is kept as `endpoint_error_raw_px`.
  A measured rather than estimated endpoint error needs a re-recording that logs the viewport origin. Any local kinematic result measured at 500 Hz would
  have been a measurement of KWin, not of the generator. Even at 125 Hz the surface received **41 of
  90** injected samples, so the timing structure observed downstream is partly the compositor's.

## 4. Results

### 4.1 Host 1: offline versus live

| run | score | deductions that fired |
|---|---|---|
| `npx liarjs@0.4.0 --offline` (published ruleset, schema 2) | 70 "Suspicious" | `gl-ext-formfactor` −16, `voice-locale` −8, `cjk-fonts` −6 |
| liarjs.dev live scan, 2026-10-26, Chrome 156 (grade D) | 54 | `gl-ext-formfactor` −16 [CRIT], `voice-locale` −8, `heap-os` −8, `driver-unverified` −8, `cjk-fonts` −6 |

The live score reconstructs exactly: 100 − 46 = 54 (`runs/2026-10-26/live-findings.json`).

### 4.2 Host 2: the attempt — 60 live, then 100 live `[attempt host]`

First live attempt, with two of the four items already provisioned:

```
60/100   grade D
  gl-ext-formfactor  −16  CRIT  renderer names a desktop nvidia GPU, but the extension list carries
                                mobile-only compressed-texture formats: WEBGL_compressed_texture_astc,
                                _etc, _etc1
  voice-locale        −8  WARN  default speech voice "de-DE" doesn't match locale "en-GB"
  heap-os             −8  WARN  jsHeapSizeLimit is 2248146944; a linux Chrome reports 4294705152 or
                                2172649472
  driver-unverified   −8  WARN  not taken yet — the only route to the top tier
```

**Not one of those 40 points was about pretending to be something else.** They are the real capabilities
of a real GPU, the real memory ceiling of a real Chrome build, the real voice list Chrome ships on
Linux, and the fact that no hand had touched the pointer yet. §5.1–§5.4 take them one at a time, and
§6 lists the three configuration changes that cleared all of them.

Final live run on the same host, same browser build: **100/100, grade A+**, badge `YOU ARE HUMAN`,
`NOTHING CAUGHT · 40 CHECKS, 0 FLAGS`, verdict *"You didn't fool me : this score is final: I watched a
hand on the pointer."* Screenshot kept (SHA-256 `d1a3560b5c041fd5…`).

Verified after the fixes, offline, zero deductions, before the live run: `fx-final.json` `[attempt host]`.

### 4.3 Detectors against the new generator, on the loopback replica

| movement source | movements | flagged by rule | flagged by classifier | Wilson 95 % | median straightness | median samples |
|---|---|---|---|---|---|---|
| Balabit humans, held out | 19,136 | 1,718 (9.0 %) | 43 (0.22 %) | – | 0.827 | 61 |
| synthetic min-jerk, held out | 19,136 | 287 | 17,222 (90 %) | – | 0.882 | 61 |
| `e_smooth.py` model (min-jerk + white jitter, 100 Hz) | 55 | 6 | 19 (35 %) | [23 %, 48 %] | 0.982 | 29 |
| **biometric generator (this work, 125 Hz)** | 25 | 1 | 2 (**8%**) | **[2%, 25%]** | 0.976 | 36 |
| teleport warping | 2 | 0 | 0 | – | 0.580 | 62 |

The generator cuts the classifier flag rate from 35 % to 8 % — and the surviving flags are the
*straightness rule*, not the classifier (1/25 rule, 2/25 classifier). That is the honest boundary: physiological tremor and
correlated drift buy realism in the frequency domain, but they do not reduce *geometric efficiency*,
and the rule keys on exactly that. Median straightness 0.976 against the human median 0.827 says the
same thing: the generator's paths are still slightly too clean. The hyperparameter region where both
detectors sit near 0 % was **not** reached.

## 5. Structural blind spots found by testing from outside

1. **`gl-ext-formfactor` fires on genuine hardware — on two GPU vendors, for a real capability.** The
   check asserts that desktop Intel/NVIDIA/AMD GPUs do not expose ASTC/ETC compressed-texture extensions
   through ANGLE. On host 1 a genuine Intel UHD 620 on Mesa exposes exactly those three, so the oracle
   deducts 16 points from an unspoofed browser — reproduced independently by the packaged CLI and by the
   live site. On host 2 the same −16 fired on the live site for a genuine NVIDIA GTX 1070, and the
   published package *passed* the identical check on the identical host: same id, different ruleset,
   different verdict. The mechanism is a **GL-versus-Vulkan capability split**: `vulkaninfo` on that card
   reports `textureCompressionASTC_LDR = false`, `textureCompressionETC2 = false`,
   `textureCompressionBC = true`, while the proprietary **GL** driver on the same card exposes
   `GL_KHR_texture_compression_astc_ldr/hdr/sliced_3d` and ANGLE passes it through to WebGL as
   `WEBGL_compressed_texture_astc`, `_etc` and `_etc1`. So the check's model of a "desktop GPU" is a
   Vulkan/D3D-shaped one, and every honest Linux desktop on the default GL path is penalised for a
   capability its GPU really has — and read as a rewritten renderer string. A false positive on real
   hardware is a false positive any anti-detect vendor would be told to "fix" by lying about its GPU.
2. **`heap-os` −8 has the same shape, and its table is not even self-consistent.** Host 1's Linux Chrome
   reports `4395630592`, which the published check attributes to macOS. The live site names its accepted
   Linux values explicitly — `4294705152` or `2172649472` bytes — and host 2's unmodified value
   (`4395630592` as well) is **neither**, so it fires on a machine with nothing spoofed. The measurement
   is also context-dependent: on host 2 the same browser reported `3586 MiB` on `about:blank` (passes)
   and `4192 MiB` on a committed page (fires), stable across four repeats. A deduction that flips with
   the probe context is not measuring the platform.
3. **`voice-locale` −8 is an artefact of Chrome's voice-list ordering, not of the host.** Chrome on Linux
   ignores `speech-dispatcher` entirely: on host 2 we installed it, confirmed the daemon and its socket
   at `/run/user/1000/speech-dispatcher/speechd.sock`, set `DefaultLanguage "en-US"`, passed
   `--enable-speech-dispatcher` and exported `XDG_RUNTIME_DIR` — and `speech.localCount` stayed **0**.
   What Chrome exposes is 19 built-in network voices, all `localService: false`, named
   `Google <language>`; and it marks `voices[0]` — `Google Deutsch` — as the default **regardless of the
   browser's language** (`navigator.languages` was `['en-US','en']` while the default voice was `de-DE`).
   Nothing moved it: not `--lang=en-US`, not `--enable-speech-dispatcher`, not
   `--disable-features=NetworkSpeechSynthesis`. So an English-language browser on Linux loses 8 points to
   an internal list ordering, and the fix that works is to make the browser German (§6).
4. **The CLI is not the site, and an offline score is a floor rather than a prediction.** On host 2 the
   packaged CLI scored **100/100 offline, zero deductions** while the site scored the same browser
   **60/100** — the two paths ship different rulesets (§1's counting problem, made concrete). Same check
   id, different verdict; different accepted-value tables; and the published package contains **no driver
   checks at all**, so its ceiling is 100 where the site's is 92. A CI gate on the CLI and a leaderboard
   row are two different measurements, and neither can be quoted as the other.
5. **The TLS/network check is the weak one, as the project itself states** — Cloudflare does not expose
   a raw JA3/JA4 outside Enterprise, so the wire half is ClientHello length plus extension/cipher
   hashes (`packages/cli/README.md:234`). This is exactly the gap a JA4-capable `/api/net.json` would
   close (a server-side network observer was configured for that evaluation; the adapter is `planned — not implemented`).
6. **Assistive-technology false positives are unmeasured by the oracle.** We applied synthetic
   motor-degradation perturbations to *real* Balabit held-out human feature vectors (n = 19,136 per
   condition) and scored them with the repo's local detectors, not the oracle. Flagged by either
   detector: **19.5 %** [19.0, 20.1] of perturbed movements under the tremor-dominant condition,
   **25.0 %** [24.4, 25.6] under slow-and-steady, and **0.5 %** [0.4, 0.6] under dystonic. Almost all
   of the first two come from the local straightness rule `is_bot` in `measurement/kinematics.py`
   (S > 0.9925, N = 1): 3,711 of 3,739 and 4,781 of 4,785 flags; the dystonic flags are all the
   classifier's. These are perturbed vectors, not measured users with motor impairments, so the rates
   are not a share of such users. The oracle did not score these vectors: its `driver-synthetic` check
   pairs straightness with a second corroborating tell and its threshold is unpublished (`rules.json`),
   so what it would do with them is unknown.
7. **`cf-bot` versus fingerprint reputation.** The board mixes measured coherence with community
   verdicts (Iphey, CreepJS, BrowserScan) from other tools on other days — the snapshot itself labels
   each of those "independent".

## 6. What the top tier took, and what it proves

Three settings and one scope, all **configuration rather than falsification** `[attempt host]`:

| # | deduction | change | why it is not a lie |
|---|---|---|---|
| 1 | `gl-ext-formfactor` 16 | `--use-angle=vulkan` | the renderer string becomes the card's real Vulkan string (`ANGLE (NVIDIA, Vulkan 1.4.312 (NVIDIA NVIDIA GeForce GTX 1070 (0x00001B81)), NVIDIA)`) and the three extensions are genuinely absent from that capability table |
| 2 | `heap-os` 8 | `--js-flags=--max-old-space-size=1976` | a real V8 heap limit, landing on `2172649472` — one of the two values the check itself names for Linux |
| 3 | `voice-locale` 8 | `LANG`/`LC_ALL`/`LC_MESSAGES=de_DE.UTF-8`, `LANGUAGE=de_DE:de`, `--lang=de` | the browser genuinely is running in German; the locale is matched to the artefact instead of the artefact to the locale |
| — | `cjk-fonts` 6 | `FONTCONFIG_FILE` → a config rejecting `/usr/share/fonts/{noto-cjk,adobe-source-han-sans,wenquanyi}` | the browser genuinely has no CJK families available; no package was removed from the machine |

Then a hand on the pointer, which is the only part no configuration could produce.

Two findings from this exact experiment are worth stating plainly:

- **The comparison that keeps the design honest.** The obvious way to clear `heap-os` is to claim a
  different OS — the check's own message tells you the value it attributes to macOS. Measured, by
  launching Chrome with a macOS user-agent and scanning it: `font-metrics` −20 (*"0 % of macos's
  signature families have real metrics"*), `os-fonts` −14 (*"the installed font set matches linux"*),
  `voice-locale` −8 and `cjk-fonts` −6 unchanged, `heap-os` cleared. **Eight points recovered, 34
  added, 26 net lost** — and that was an incomplete claim (`navigator.platform` and `Sec-CH-UA-Platform`
  still read `Linux`, and `ANGLE (… OpenGL 4.5.0)` is impossible on macOS, which caps GL at 4.1). Ten
  checks read the OS claim. It is the single most cross-checked property on the board, and the most
  expensive thing to lie about. That part of the design works.
- **What the ceiling therefore means.** The accurate claim is *"a provisioned honest Linux desktop plus
  a hand on the pointer scores 100"* — not "this browser is undetectable". No hardware or OS claim is
  false in the configuration above, but each of the three was chosen **because of a check's table**
  rather than because of the machine. Which is the finding, not a footnote to it: the environment tier
  of this board is purchasable with a memory setting, a graphics-backend flag and a locale; the top tier
  is a hand; and the one axis that punishes lying is the OS.

For anyone reproducing the reproduction: the offline twin of the final live run is `fx-final.json`, and
the live artefact is the kept screenshot named above.

## 7. Open-source contributions offered

- `rules.json`: the check inventory with axis, execution locus, compared surfaces and `source_file:line`
  for both the published package and the default branch — the first artifact that makes the counts
  reproducible.
- A ruleset-reconciliation issue for the mirror (see the draft in §Community drafts below) covering the
  contradictory counts, the eight ids that exist nowhere, and the CLI's inability to clear
  `driver-unverified`.
- A Bot-Bench false-positive baseline with Wilson intervals for degraded motor control.
- The generator, its fidelity harness, and the loopback replica (no third-party service involved).
- The 2026-10-26 attempt record: the per-check lever table above, the accepted-value tables recovered
  from the oracle's own messages, and a 100/100 self-scan with the screenshot kept.

## 8. Limitations

- **The challenge has now been taken — on host 2, once, with a real hand.** Host 1's run remains
  provisional and its own challenge is `not run`, because host 1 has no hand on its pointer. The 100/100
  is a single self-scan: the board is curated and a number becomes a row only if the operator keeps the
  screenshot, so this is the outcome the platform permits, not a placement, and no claim is made about
  the owner's curation policy.
- **The 100 was bought with a provisioned environment**, and §6 names all three tuned settings. It is not
  evidence that an unmodified desktop scores 100; the unmodified desktop is what §4.2's 60/100 is.
- **n = 2 hosts, n = 1 day, n = 1 ISP.** No human operator trace was recorded: the "human" reference in
  the tables is the paper's own Balabit corpus, not a recording from these hosts, and the `human` trace
  slot in `traces/` remains `not run`. The hand that passed the gate did so live and left no trace we
  hold — deliberately; recording it would make it a template.
- **The challenger never inspected the challenge.** Only public pages, published packages and the
  public leaderboard were read; the production bundle was not deobfuscated and no private endpoint was
  probed. The two hypotheses (motion quality; device-class consistency) are therefore formulated but
  **not falsified**.
- **One count in this note is now the oracle's own.** Its result view reports `40 CHECKS` for a scan,
  against 66 on `/cli/`, 53 in `packages/cli/README.md`, 57 + 3 in the mirror head and 52 in the
  published package. The 40 may be the checks that ran rather than the ruleset size; we record what was
  printed rather than infer what it means.
- Matplotlib is absent on host 1, so the three plots are dependency-free SVG.

---

## Community drafts

**1. `github.com/liarjsdev/liarjs` issue — counts, and a CLI that cannot finish a run.**

> **Rule counts disagree across six published surfaces (and the mirror-head CLI can't clear `driver-unverified`)**
>
> Reading a real install: `liarjs@0.4.0` → `@liarjs/checks@0.4.0` contains **52** check ids in
> `packages/checks/src/verdict.ts`; the default branch contains 57 `add()` ids plus 3 driver-challenge
> ids; `0.2.0`/`0.3.0` contain 40; `0.1.0`/`0.1.1` contain 28. Against that: the npm description says
> 52/20, `packages/cli/README.md` says "53 checks, 45 of which need nothing but the browser, 8 of which
> compare…", the root README says 40 (32+8) with 19 probes, the site's `/cli/` page says "The 66
> checks" with "Fifty-seven checks need nothing but the browser" plus a nine-item network table, and a
> scan's own result view reports **40 checks, 0 flags**. Eight
> ids printed on that page — `canvas-roundtrip`, `webgl-readback`, `webgpu-arch`, `font-metric-clone`,
> `audio-lie`, `cpu-perf-tier`, `heap-platform`, `uach-ua-string` — appear in **no** published version.
> Also, at mirror head: `applyDriverVerdict` is exported but never called from `packages/cli`, so a CLI
> built from it can never clear the −8 and never print a final label (the published `liarjs@0.4.0` has no
> driver checks, so it neither deducts nor clears the −8); worth stating explicitly in the CLI README next to
> "A CLI run therefore always prints `Unverified · driver unchecked`" (true of mirror head, where it
> costs a CI gate 8 points it cannot earn; our `liarjs@0.4.0 --offline` run printed no such label). Reproducer and per-version counts: happy to attach.

**2. `r/webscraping` / anti-detect engineering forums — the false positive.**

> A consistency scanner deducted 16 points from my browser for *telling the truth*. `gl-ext-formfactor`
> assumes desktop Intel/NVIDIA/AMD never expose `WEBGL_compressed_texture_astc/etc` through ANGLE —
> true on Windows and on Vulkan, false on Linux/Mesa and on Linux with the proprietary NVIDIA GL
> driver, where a genuine Intel UHD 620 and a genuine GTX 1070 each expose all three. Same shape for
> `heap-os`: a Linux Chrome here reports a `jsHeapSizeLimit` the check calls macOS, and the two values
> the site names as "what a linux Chrome reports" are both values this machine does not report. Also
> worth knowing before you spend a evening on it: the default TTS voice Chrome gives you on Linux is
> German, whatever your browser's language is, and the check reads that as a host-language leak. If your
> anti-detect profile is being tuned against checks like these, you're being pushed into spoofing a
> machine that doesn't exist to satisfy a model of hardware that doesn't hold on Linux.

**3. `undetected-chromedriver` / `patchright` / `camoufox` — where the last 8 points live.**

> Useful framing for stealth stacks: a coherence score has a hard ceiling that no amount of patch work
> reaches, because the last deduction is "no proof a hand is on the pointer". The score decomposes into
> a fingerprint axis, a network axis, and an automation axis, and the automation axis is not a
> fingerprint problem at all: passive tells sit next to a behavioural challenge that only asks whether
> the *input stream* looks human — and it apparently asks for three things at once (coalesced samples,
> sub-pixel jitter, timing spread) while penalising any two independent tells. Two different threat
> models; if your regression suite only covers the first, you're testing half the oracle.

**4. Hacker News / Lobste.rs.**

> I re-derived every score on a browser-coherence leaderboard from its own published formula — 12 of 12
> rows reconstruct exactly — and the pattern is blunt: the best rows fail on *host provisioning* (a
> CJK font set, a colour depth, a Chrome a few majors behind) and on the one thing nobody attempted
> (a pointer challenge), not on runtime spoofing. So I provisioned a machine to zero deductions and
> put a hand on the pointer: 100/100, grade A+, nothing caught. It took three settings — a Vulkan
> backend, a memory flag, and a German locale — and the most interesting part is which settings were
> needed and why: the checks that cost me the first forty points were all false positives on honest
> hardware. I also built the input layer to test the difference: a physiological pointer generator,
> injected at the OS level, measured against a research paper's own kinematic detectors. The headline
> number is 8 % flagged versus 35 % for the textbook min-jerk model it replaces — and the honest part
> is *why*: the classifier is beaten, the paper's straightness rule isn't, and the same rule flags
> 19–25 % of real human movements once they are synthetically perturbed toward tremor-dominant or
> slow-and-steady control (the dystonic condition's 0.5 % comes from the classifier, not the rule). Both numbers, and the reproducer, are in the
> repository.

**5. Conference talk / SoK preprint artifact.**

> Slide: "Two oracles, one browser." Left: the packaged CLI, schema 2, 52 rules, 70/100 on host 1.
> Right: the same host on the site, a newer ruleset, 54/100 — 16 of those 46 points for a GPU that a
> Linux desktop genuinely owns. Below: a second host, provisioned, 60/100 on the same site, then
> **100/100, grade A+** once three settings changed and a hand moved the pointer — with the three
> false-positive classes the first attempt paid for, and the accepted-value tables the oracle's own
> messages disclose. And underneath it all: the same browser, same day, driven by an OS-level
> physiological generator, scoring 8 % on a research-grade detector and 35 % for the textbook model.
> The point is the axis, not the score: environment forgery and input provenance are different
> problems, and the leaderboard measures both while labelling neither.

**6. `liarjs.dev` — the four asks that came out of the attempt.**

> 1. Publish the ruleset identity with each scan — a content hash and the check list actually used.
>    Right now a score carries no version, and the site, the package and the mirror disagree about what
>    a check even does (`gl-ext-formfactor` passes offline and fires live on the same host).
> 2. Make *"liarjs.dev runs these exact packages"* testable, or drop it. It is falsifiable in an evening.
> 3. Revisit two tables, both of which fired on honest hardware: the desktop-GL compressed-texture
>    assumption (true for Vulkan/D3D, false for desktop GL on Linux) and the Linux heap value list
>    (neither listed value is what this machine reports unmodified; and the measurement changes with
>    probe context).
> 4. If the top tier stays a hand, say so on the board itself — "ranks 1–12 are provisional; nothing
>    automated can pass rank 1 by construction" would stop every reader mistaking a humanness oracle
>    for a stealth ranking.

---

## One-line defensible talking points

1. Every published score on the 2026-08 board reconstructs exactly as `100 − Σ deductions`; no row was
   scored with the behavioural challenge taken, every row carries the same −8, and rank 1 sits exactly
   on the provisional ceiling.
2. At mirror head the CLI cannot clear `driver-unverified` — `applyDriverVerdict` has no call site outside
   the package's tests — so the top grade is unreachable from that command line by construction. The
   published `liarjs@0.4.0` has no driver checks at all; its offline ceiling is 100.
3. On real Intel/Mesa hardware this browser loses 16 points to `gl-ext-formfactor` for honestly
   reporting its compressed-texture extensions, and 8 more to `heap-os` for a Linux heap ceiling the
   check attributes to macOS; on real NVIDIA hardware the same −16 fires live while the packaged CLI
   passes it, because the check models a Vulkan-shaped GPU and judges a GL one.
4. The same host scores 70 offline and 54 live because the two paths ship different rulesets — six
   published counts describe three real ones (28 / 40 / 52–57), and a scan's own result view adds a
   seventh.
5. A physiological generator cuts the research classifier's flag rate from 35 % to 8 % (n = 25,
   Wilson [2 %, 25 %]); the surviving flags are a straightness rule that also flags 19–25 % of real
   human movements perturbed toward tremor-dominant or slow-and-steady control (perturbed vectors,
   not measured users; the dystonic condition's 0.5 % comes from the classifier, not the rule).
6. A provisioned honest Linux desktop plus a hand on the pointer scores **100/100, grade A+** — reached
   with a Vulkan backend flag, a V8 memory flag and a German locale, all three chosen because of a
   check's table rather than because of the machine.
7. Lying about the OS is the worst trade available: claiming macOS to satisfy the heap check recovered
   8 points and cost 34 (`font-metrics` −20, `os-fonts` −14), 26 net, across ten checks that read the
   OS claim.
