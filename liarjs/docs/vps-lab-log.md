# VPS provisioning lab — measured record

Second host for the host-provisioning question. Everything here is `--offline`: no outbound request,
all eight network-axis checks skipped by design (`packages/cli/README.md:124,217`), so the datacenter
egress never contaminates the JS-layer signal. Artifacts in `liarjs/vps/`.

## Box

    host vps-host   Ubuntu 26.04.1 LTS   kernel 7.0.0-38-generic   6 vCPU   25 GiB   197 GB free
    Chrome 155.0.8059.84 (/usr/bin/google-chrome)      prefix 198.51.100.0/24, AS64500 (hosting provider), DE
    /dev/dri/card0 only - no render node            font families 42 -> 44     WenQuanYi CJK faces 3
    no speech backend (no speech-dispatcher, no espeak)      node v22.22.1 / npm 9.2.0 / xvfb (installed)

Installed on the box for this lab: `nodejs npm xvfb speech-dispatcher espeak-ng fonts-liberation
fonts-dejavu-core fonts-crosextra-carlito fonts-crosextra-caladea`. All of it is ordinary host
configuration — what a desktop has — not client patching. `--no-sandbox` is required (running as root
with `kernel.apparmor_restrict_unprivileged_userns=1`) and is held constant across every run, so it
cancels in the before/after comparison.

## Runs

All: `LIARJS_CHROME_ARGS="--no-sandbox --disable-dev-shm-usage"`,
`xvfb-run -a -s "-screen 0 1920x1080x24" npx -y liarjs@0.4.0 --offline --json`.

| # | configuration | score | non-ok checks |
|---|---|---|---|
| 1 | baseline | 72 | `font-metrics` −20, `voice-locale` −8 |
| 2 | + speech-dispatcher + espeak-ng + metric font sets | **72** | unchanged — `liarjs diff` reports "no check changed status" |
| 3 | + `fc-cache -f` | 69 | same two + `conn-rtt` −3 |
| 4 | + `--lang=en-US` | 72 | same two; `defaultLang` still `de-DE`, 19 voices present |

For comparison, the same offline ruleset on the workstation (Chrome 156, Intel UHD 620, 743 font
families): **70** — `gl-ext-formfactor` −16, `voice-locale` −8, `cjk-fonts` −6.

## What the measurements say

1. **A browser with no working GL escapes the GL deductions.** The VPS has no render node, WebGL does
   not initialise, and `gl-ext-formfactor` (−16 on the workstation) simply never fires — there are no
   extensions left to compare. `gpu-triad` reports `info −0`: "WebGPU not available; only WebGL GPU
   present." A coherence checker cannot find an inconsistency in a capability that is absent, so
   **missing capability reads as coherence**. That is the same blind spot the site's own copy admits
   from the other direction ("a consistency scanner has nothing to say about a consistent browser").
2. **`font-metrics` (−20) and `cjk-fonts` (−6) are in tension.** The minimal image fails
   `font-metrics` (no signature family resolves to its own metrics — `SIGNATURE.linux` is
   `DejaVu Sans/Serif, Liberation Sans/Serif, Ubuntu, Cantarell, Nimbus Sans`,
   `packages/collect/src/probes/fonts.ts:178-182`); the rich workstation fails `cjk-fonts`. Adding
   fonts fixed neither here: after installing four of the seven Linux signature families and
   refreshing the font cache, only **16 of 44** host families are visible to the browser (each run's
   `client.summary.fontCount`, `packages/collect/src/summary.ts:111`; host counts from
   `vps/env-before.txt` and `vps/env-after.txt`) and every signature family still measures the
   collapse width. "More fonts" is not the lever.
3. **`voice-locale` (−8) resists every lever tried.** It fires on both hosts, and on the VPS it
   survived installing a real speech stack (19 voices enumerated), `fc-cache`, and `--lang=en-US`;
   `client.speech.defaultLang` is `de-DE` in all four runs *and* on the workstation. The check only
   compares primary subtags (`verdict.ts:602-608`: it reads `client.speech?.defaultLang` at `:603` and
   compares `split('-')[0]` against the locale at `:604-608`), so on Linux Chrome this looks like a
   near-constant deduction justified as "may reveal the real host OS language" — while revealing
   nothing of the sort.
4. **`cjk-fonts` keys on specific families, not on CJK presence.** 3 WenQuanYi faces here → no
   deduction; 83 families including Noto CJK on the workstation → −6. The probe's own `CJK` list
   (`fonts.ts:75`) decides.
5. **Single-scan scores carry ≥3 points of noise.** `conn-rtt` −3 appeared in 1 of 4 identical runs.
   Every board row is one scan.

## Verdict for the #1 question

The box does not help. Offline — with the entire network axis removed, its best case — it scores
69–72 against the workstation's 70: a wash. Online it is worse, not better: a DE hosting ASN,
`tz=UTC` against that exit, no render node. And it cannot take the challenge, so there is no hand to
put on the pointer. What the board actually rewards is *provisioning*, and this host is not better
provisioned for it — it is differently bad (`font-metrics` instead of `cjk-fonts`).

## What it is good for

A disposable, repeatable provisioning loop — `--offline` before/after plus `liarjs diff`, which is
what `liarjs/diffs/` was created for. Two levers are now *measured negatives* rather than guesses.
Still open, in order of value:

1. the font set that satisfies `font-metrics` **and** `cjk-fonts` at once (or proof that none does on
   Linux) — the biggest single deduction measured on either host;
2. whether `DefaultLanguage en-US` in `/etc/speech-dispatcher/speechd.conf` moves `defaultLang`
   (untested; `--lang` and a bare backend install both failed);
3. the Windows row in `rank-one-reachability.md`, which this box cannot test at all.

## Caveats

JS layer only (`--offline` skips all 8 network checks); Chrome 155 here vs 156 on the workstation;
headed under Xvfb; `--no-sandbox` constant across runs; single runs per configuration, with the
variance noted above.
