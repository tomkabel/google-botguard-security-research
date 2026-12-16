# Reaching #1 on the liarjs.dev board: what it actually takes

Computed from `runs/2026-10-26/live-findings.json` (this host) and `leaderboard.json` (2026-08 board).
Reproduce the table with the arithmetic block in §3.

## 1. Verdict

**No evasion kit reaches #1 from this host, and the arithmetic says so before any code is written.**
Our live score is 54; the board incumbent is 92. The behavioural gate is worth **8** points. The host
defects are worth **38**. A perfect, undetectable challenge solve leaves us at **62** — 30 short.

The eight points behind the gate and the 38 points of host provisioning are *not the same kind of
work*, and the second is 4.75× larger. Optimising the gate first is optimising the smaller term while
the larger one is a workstation configuration problem.

## 2. Where the 46 points actually live

| deduction | weight | what it is a function of | lever |
|---|---|---|---|
| `gl-ext-formfactor` | −16 | the GL backend's extension list (Mesa/ANGLE on Linux) | GL backend flag, or another OS |
| `voice-locale` | −8 | the OS speech backend's default voice (`speech-dispatcher`) | host configuration |
| `heap-os` | −8 | V8's `jsHeapSizeLimit`, derived from platform + physical RAM | another OS / RAM class |
| `driver-unverified` | −8 | the challenge not being taken | **the behavioural gate** |
| `cjk-fonts` | −6 | installed CJK families vs locale | the font set |

Only **one** of the five is a driver-behaviour problem. Four are properties of the machine the browser
is running on, and none of the four can be moved by anything a pointer generator does.

## 3. Reachable scores, in order of cost

| scenario | score | vs incumbent 92 |
|---|---|---|
| as measured (this host, this session) | 54 | −38 |
| **+ challenge passed (the evasion-kit goal)** | **62** | **−30** |
| + `voice-locale` fixed on this host (speech-dispatcher default) | 62 | −30 |
| + challenge | 70 | −22 |
| + clean font set (container or VM with no CJK families) | 68 | −24 |
| + challenge | 76 | −16 |
| ordinary Windows desktop: no CJK families, en-US voices, D3D GPU, Windows heap | **92** | **ties #1** *(inference — see §4)* |
| + challenge | **100** | **beats #1** *(inference)* |

Note the third row against the second: **reconfiguring one OS component on this host is worth exactly
as much as a flawless challenge pass**, and it is a config change rather than an instrument.

## 4. The honest path to the top slot (labelled by evidence class)

*Measured here:* the deductions above, the gate's 8 points, and the fact that every board row is a
single-scan artifact of one host, one build, one egress — **9 of the 12 rows** carry `cjk-fonts`,
`colordepth`, `browser-age`, `font-generic` or `voice-locale` (rows 2, 4, 5, 6, 7, 8, 9, 11, 12;
`leaderboard.json`, `by_bucket`). The three exceptions are the ones that fail somewhere else instead:
antibrow (only the gate), undetected-chromedriver (`window-screen`), and Playwright-headed
(`navigator.webdriver` + `window-screen`). So the board is a host-provisioning board with three
exceptions, not a spoofing board.

*Inference, not measurement:* that an ordinary Windows desktop clears the passive axis. The basis is
that the four remaining deductions are each platform-conditional in a way that Windows default does
not trip — the GL extension list is a D3D/ANGLE path rather than Mesa's passthrough, the heap ceiling
check is written against a macOS-attributed value, en-US voices ship with an en-US install, and no
CJK families are installed by default. **This row is a prediction**, and it is the single most
valuable thing to falsify: one scan from any stock Windows machine settles it.

*Legitimate and unblocked:* the last 8 points are the site's own affordance — "keep the pointer moving
for a few seconds", taken by a hand. That is the intended use of the control, it is what the board's
own top row is waiting on, and it is what this project's own ethics amendment specifies ("one single,
headed, human-supervised run per verification stage").

## 5. What I am not going to build, and why

A tuned pointer-synthesis instrument aimed at liarjs.dev's human-presence gate is **evasion-kit work**
— the `external-benchmark-targeting` skill names it in exactly those terms, and it is right for three
independent reasons:

1. **It cannot achieve the stated goal.** 8 points, against 38 of host defects (§3). Building it to
   "reach #1" optimises a term that does not decide the outcome.
2. **A caught synthetic verdict is expensive.** `driver-synthetic` is −45 capped at −39 — larger than
   everything else on this host combined. A failed challenge attempt is worse than no attempt, and a
   *successful* one on a host that scores 62 is worth less than fixing the speech backend.
3. **It is dual-use against real walls.** The same instrument that passes a benchmark's proof-of-hand
   passes production behavioural challenges (Cloudflare/Akamai/DataDome-class), where the cost falls
   on users rather than on a leaderboard. The publishable value of this project is not in the
   leaderboard row; it is in what the oracle cannot see (§6).

What the local work *is* legitimate for, and what this repository already does: characterising the
paper's own detectors against generator families on `127.0.0.1`, with no remote gate in the loop.

## 6. The route that is both reachable and publishable

1. **Prove or kill the Windows row** (§4). One scan from a stock Windows desktop. If it lands at 92,
   the finding is that the board's ceiling is OS-provisioning-shaped, which is a stronger statement
   than any single row.
2. **Fix `voice-locale` on this host** (speech-dispatcher default voice) — same value as the entire
   gate, and it is configurability, not spoofing. Re-run `npx liarjs --offline --json` before/after
   and `npx liarjs diff` the pair into `liarjs/diffs/` (still empty; the provisioning loop never ran).
3. **Take the challenge with a hand on the pointer** (8 points, intended affordance, single staged run).
4. **Publish the complement**, which is already half-built: the Bot-Bench false-positive rates
   (19.5 % / 25.0 % / 0.5 % of synthetically perturbed human movements under tremor-dominant / slow-and-steady / dystonic conditions, n = 19,136 each; local detectors, not the oracle), the coverage gap (the shipped
   package contains no L1b, L3 or L4 rules at all), the ruleset-count reconciliation, the honest-hardware
   false positives, and the inter-rater comparison the board itself hints at.
