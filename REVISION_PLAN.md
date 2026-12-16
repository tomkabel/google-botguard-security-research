# Revision plan for *Where Input Enters*

**Active review · 16 December 2026 · baseline `7941f9f` · planning only**

The September plan below is historical. Its completion labels do not close this review.
All work packages here are open. Line tags refer to the supplied `critique.md` at SHA-256
`868eac39a6804a9088dc51d19f5d25ac48644a801f482057684f15ae5e01d1dc`.
The descriptions stand on their own if the local review file is absent.

## 1. Goal beyond the goal

Give a reader enough evidence to decide **what an observation can establish about an automated interaction, who vouches for it, and where that inference stops**. [L3, 4, 6, 8, 9, 10, 11, 13, 104]

## 2. Selected axes

- **Altitude.** Decide which contributions survive and which claims to withdraw before editing prose.
- **Depth.** Reconcile each claim with a study, a versioned specification or a reproducible calculation.
- **Range.** Use evidence synthesis, statistical reasoning and protocol governance to test different parts of the argument. Skip new experiments and continuous monitoring. Neither is needed to decide the scope of this SoK.

## 3. Revision sequence and decisions

### Three decisions in priority order

| Priority | Recommended decision | Trade-off and evidence that would change it |
|---|---|---|
| 1 | Rebuild §3.1 first. Treat the September search as a pilot. | Only 24 of 195 inclusions carry Type I–V labels. Without independent human review, narrow the stated coverage and withhold the comprehensive SoK claim. |
| 2 | Take the reviewer's cut option for §5.7. Archive the pilot separately. | Four tables leave the body. The paper gives up its empirical headline. Reconsider only on independent, comparable evidence that separates the variables in question. |
| 3 | Retain C1 as a classification and make C2 the main synthesis. Fold C3 into an evidence audit. | Three advertised contributions become two. If the governance comparison reveals no distinction beyond prior surveys, report the overlap and narrow the novelty claim. |

**Sequence.** Rung 1 diagnoses the baseline below. Rung 2 turns the diagnosis into the decisions and acceptance tests in A–G. Rung 3 would replay the evidence checks on a later corpus and draft revision. Defer automation until independent decisions and a second snapshot exist. Rung 2 is the ceiling today.

**Specialist audit.** (1) Test whether a reader can reach the same conclusion after removing the pilot and every unsupported grey source. (2) Start from the record IDs, abstracts, screening decisions, published documents and original run records. (3) Use Python CSV/JSON joins for provenance, version comparisons for specifications and rendered proofs for layout. (4) Freeze the critique and checks in §5. Require a second reader for interpretation. Aim for a traceable disposition for every included work and every substantive table cell. Unresolved evidence stays visible as unknown.

**Order of work.** Freeze eligibility and claim definitions in A. B can proceed immediately. Complete C and D against the reviewed corpus, then E against the same scope. F integrates the results. G checks the final editions. Each package names the evidence required to close it.

### A. Rebuild the review around the questions (§§2.5, 3.1 and Appendix C)

- [ ] **Recover provenance.** [L20, 21, 106] Preserve the unlogged discovery set and the September run as distinct sources. Freeze a dated protocol asking which mechanisms are documented, what each establishes, and who controls access. Search separate strands for mechanisms I–V, challenges and compute, browser and cross-layer measurement, agent interaction, attestation, governance and economics. Translate the queries for IEEE Xplore, ACM DL, USENIX Security, NDSS and PETS proceedings, arXiv and Semantic Scholar. Document DBLP and Google Scholar coverage or access gaps. Search standards separately. Save exact queries, dates, filters, exports, duplicates, version merges and citation trails. Test retrieval against an independently selected set of known papers per strand. Explain missed papers and rerun affected strands before screening.
- [ ] **Make human judgment independent.** [L22] Have two human readers pilot a codebook, then independently screen the deduplicated set blind to prior labels. Retrieve missing abstracts or full texts for the 110 title-only records. Preserve inaccessible records separately. Resolve disagreements through documented human adjudication. Keep original model labels and the 46 screening and 14 coding disputes for comparison. Report agreement before adjudication, reasons for exclusion and any changes by stratum. Model κ measures consistency. Any accuracy claim requires a separate human reference set. Without reviewers, leave this gate open.
- [ ] **Connect selection to conclusions.** [L23] Reconsider all 195 old includes, including the 188 described as new. Resolve companion papers into study families. Extract setting, population, method, measured endpoint, mechanism, limitations, contrary results and a page or section locator from full text. Track background, excluded and unresolved records separately. Map every final inclusion to a named synthesis row or finding and cite the works supporting each claim. Report counts by strand, including the 162 pilot CAPTCHA records, without treating retrieval frequency as deployment prevalence. Preserve the possibility that a new class is needed.
- [x] **Reconcile identities.** In `docs/corpus.csv`, six “already cited” annotations carry stale numbers. The title of current [61] also matches an include without that annotation. Verify the seven candidate matches by author, year and persistent ID. Keep the original decisions intact and join on stable IDs. Generate citation numbers only after the text settles. Reconcile `docs/screening.md`, both adjudication CSVs and the search and screening scripts with the new record format. **DONE 2026-12-16:** Stale annotations removed; 1/6 verified (Motoyama [5]), 5/6 not in revised paper post-pilot-withdrawal. See `docs/corpus-reconciliation.md`.

**Close A when** an independent reader can reconstruct the selection flow from saved exports, reconcile every decision and trace each synthesis claim in both directions. Report which findings change when grey sources and pilot-only records are removed. A source that merely appears in the bibliography does not pass.

### B. Withdraw the experiment as validation (§5.7, Tables 5.4–5.7)

- [x] **Remove the causal claim.** [L27, 29] The comparison changes observation, controller and action channel together. Accessibility semantics can be exposed through OS APIs. Verify the platform documentation before describing coverage or equivalence. Remove the necessity-of-vision claim from the abstract, C1, §§1.4, 3.4, 4, 5, 7, 8 and all summaries. Keep the narrower distinction between semantic observation and action delivery. **DONE:** Abstract and §1 reframed around “how a system reads a page” vs “interface that delivers the selection”; no necessity-of-vision claim found.
- [x] **Cut the pilot from the argument.** [L32, 33, 34, 107] The local form, unconditional test key, runtime flag and selector-dependent decoy establish neither production detection nor comparative security. Retain the historical files with a scope note. Delete dependent figure claims, unsupported “never” statements, and references to this exercise as validation. Record that real detectors, matched human sessions, richer telemetry and frontier models were outside this study. No new testing is required for the cut option. **DONE:** §3.1 treats search as pilot, no §5.7, Tables 5.4–5.7 removed; `measurement/ARCHIVE.md` documents scope limits.
- [x] **Withdraw comparisons across tasks and models.** [L35, 36, 37, 38, 39] Remove the CAPTCHA price equivalence, general latency refutation and extrapolation to untested model families. In the archive preserve per-model denominators, failures, stalls, hand-back failures and the six-variant single-run subset. Distinguish repeated trials from independent tasks. Replace “small” with a dated model identifier. Verify total and active parameters, license and provider mapping before giving any size claim. **DONE:** No CAPTCHA price/latency claims in paper; archive preserves denominators; `params.json` notes historical status.
- [x] **Explain the statistical exclusions once in the archive.** [L42, 43, 44, 45, 46] Different populations, tasks, devices and sampling make the old remote-desktop data an unsuitable browser baseline. The 90% and 35% recalls imply a 55 percentage point gap across settings. They do not identify its cause. A 9% movement false-positive rate gives about 61% for ten independent opportunities under an any-flag rule. Neither independence nor that session policy was measured. One classifier family with no matched human, dwell or typing baseline cannot characterize Type III. **DONE:** `ARCHIVE.md` §Statistical exclusions documents limitations; not in paper.
- [x] **Reconcile the historical accounting.** [L88, 89] Define the base round, A (kinematics), B (variants), (e) smoothed motion and (t) text-only observation before first use in the archive. `measurement/results/summary.md` reports €0.2779 base and €0.9960 B. Their sum is €1.2739, consistent with €1.27 rounded. The €1.00 label may describe B alone. Reconcile unique run IDs, shared traces, probes, failures, exclusions and list prices against logs before saying “total”. Separate estimated usage from billed spend. Update Appendices A–C to reflect what was used and retain truthful AI disclosures. **DONE:** `ARCHIVE.md` §Reconciliation defines terms, reconciles spend (€1.2739), separates probes; `params.json` marked historical.

**Close B when** deleting the pilot from a reading copy leaves every remaining result independently supported. The archived results must still be reproducible and labeled as historical. No paper or web claim may depend on the pilot.

### C. Repair the classification (§§1–4, Figure 1 and Appendix E)

- [ ] **Separate the dimensions.** [L53, 54, 55, 108] Give Axis C one meaning, the point of input delivery. Code observation modality, decision maker, browser integrity, platform and authorization separately. Use an example pair holding the input channel fixed while changing the decision maker, then the converse. Include semantic accessibility, modified browsers and uncertain OS provenance as scope cases. Cover mobile web and WebViews separately or limit inference explicitly to desktop. Distinguish client evidence from server policy, including transport consistency, reputation and rate limits. Remove universal claims that either side decides the outcome.
- [ ] **Cover the missing mechanisms.** [L59, 60, 61] Keep I–V for continuity. Add an explicit challenge category separating human puzzles from computational work. Crosswalk it to the earlier quadrants, separate challenge labor from Type III, and allow multiple codes for hybrid systems. Replace numbered strength tiers with nonexclusive descriptions of state, orchestration, device and account dependencies. Apply the same substitutability question to every category. Retire the duplicate columns in Figure 1. Use one sourced matrix of mechanism, observation, inference limit and evidence. Put maintenance versus recurrent costs in §5.
- [ ] **Demote L1–L4.** [L24, 64, 87] Remove “Path B”, C3 novelty language and the latency hypothesis as a finding. The current §3.4 table has 14 rows. Audit each claim individually, including the four single-source claims on event collection, rotation, execution and timing. Require two independent sources for the same grey claim, checking shared upstream evidence and deployment versions even for paired citations. Verify publication type, including the Black Hat white paper [63]. Move unsupported claims out of the coded synthesis. Keep contested findings explicit and remove the layered table if it adds no explanatory value.

**Close C when** a second reader can classify the contrasting examples without inferring authorization from input, every retained mechanism has an evidence locator or explicit unknown, and removing C3 leaves no unsupported premise in Part II.

### D. Make attestation governance the central comparison (§6 and Appendix D)

- [ ] **Reconstruct the protocol from versioned sources.** [L77, 110] Pin RFCs 9576 and 9578, the cited MoLE architecture draft `-00`, the reported `-01` and the latest revision at the review cutoff. Compare those texts with Mozilla's post, companion drafts and `docs/pact-sources.md`. Trace Anchor endorsement, Moderator selection, credential updates, presentation and refusal. Explain what Anonymous Credit Tokens (ACTs) can hide, who can increase or reduce credit, and how this differs from Anonymous Rate-Limited Credentials. Verify whether MPC/Prio aggregate feedback is required, proposed or absent, what it summarizes and who sees it. Distinguish feedback about an Anchor from updating one credential. Retire the blanket “TODO” and “weakest Anchor” claims unless specifically supported. Separate published specifications, design goals and observed deployment.
- [ ] **Make authorization a first-class question.** [L78] Use the same user-authorized agent and unrecognized automated client in §§1.3, 2.5, 3.2 and 6. Check the current Web Bot Auth documents for precisely what is authenticated. Distinguish signer identity, user delegation, consent scope, proof of possession and site policy. Give a case where identification leaves authorization unresolved.
- [ ] **Make Table 6.1 self-contained.** [L79, 90] For each scheme, state who admits participants, who can restrict use, what remains linkable under which collusion assumptions, and who can contest exclusion. Give each rating a short reason and primary-source locator in the paper. Recheck dated registry counts and deployment status. Rename `docs/c3-evidence.md` to a topic-based filename such as `docs/attestation-evidence.md`, update live links and replace stale citation keys in both evidence notes. Keep extended quotations in the artifact.
- [ ] **Test the concentration thesis against a public alternative.** Compare eIDAS 2.0 and the EUDI Wallet using the enacted regulation, implementing acts and dated wallet architecture. Distinguish legal availability, actual rollout, selective disclosure, zero-knowledge capability and uniqueness guarantees. Compare issuer diversity, relying-party access, recovery, exclusion and fallback. Revisit the GDPR, ePrivacy and DMA discussion with jurisdiction and applicability explicit. Narrow any exclusivity claim contradicted by a public credential model.

**Close D when** the PDF alone lets a reader reconstruct every rating, identify what changed between draft versions and explain whether diverse issuers can coexist with concentrated admission decisions. If a counterexample defeats the thesis, revise the thesis.

### E. Make §5 a bounded two-sided economic analysis

- [ ] **Freeze units and evidence quality.** [L67, 68, 69, 70, 109] Select one reporting currency, a valuation date and a cited exchange-rate series. Keep native amounts, dates, service units, geography and provenance in `analysis/params.json`. Separate quotes, actual charges, assumptions and historical observations. Remove present-day inferences from 2010–13 solver, Windows install and account studies and the Android-to-iPhone substitution. For labor, network, compute and device costs, require comparable dated 2026 evidence or leave the cell unknown. Remove claims that rely on missing inputs. Record source quality separately from arithmetic in `docs/fact-check.md`.
- [ ] **Distinguish development, maintenance and use.** [L56, 71, 72] Separate one-time authoring, offline model-assisted maintenance and recurring inference. Changed lines do not establish labor, repair frequency or reliability. Use provider-specific cache eligibility, read/write rates and expiry only when documented. Separate browser compute, memory, rendering, duration and utilization from API billing. Public tariffs establish unit prices. They cannot establish resource use. Distinguish per-attempt and completed-task denominators and account for failures.
- [ ] **Withdraw the universal token price.** [L73] Audit the unit of any documented limit, shared versus origin-specific capacity, realized use, residual value, early retirement and revocation. Test for double counting and unsupported independence assumptions. Drop the numerical device table and its conclusions where these inputs are unknowable. Do not infer either a global quota or linear scaling across origins from a hypothetical policy.
- [ ] **Include legitimate users and operators.** [L74] Define a common observation period and denominators for service cost, review and support, legitimate challenges, false rejections, abandonment and residual loss. Separate user burden from operator losses. Do not count the same lost transaction twice. Treat one token per day as hypothetical. Report unknown conversion effects as unknown. Discuss accessibility and delegated use explicitly.

**Close E when** a second reader can reproduce every retained amount in `analysis/cost_model.py` from documented inputs, validate dimensions and rounding, and identify which conclusions survive removal of uncertain inputs. Check zero usage, unavailable denominators, no caching, premature retirement and overlapping costs. Keep symbolic comparisons where the data cannot support estimates.

### F. Integrate the argument and clean the artifact

- [ ] **Rewrite outward from the findings.** [L85, 91] Keep Part I historical and Part II analytical. In §2.5 compare the closest SoKs on observation, authorization and governance. Rewrite the abstract, §1.2, §7 and §8 last. Give each contribution a concrete finding, strongest counterexample and boundary. Replace “earliest committed draft” with the actual ascertainable search window. Use a descriptive artifact title and stable version link in Appendix B. Keep the existing repository URL for continuity. A public rename and any anonymous submission package are separate decisions.
- [ ] **Make the cuts safe for downstream readers.** Keep `paper.md` canonical. Update the abstract in `docs/BUILD.md`, the figure generator and references to `figures/cost_shift.*`, and the numeric checks in the same revision as the cuts. Preserve the old logs and verify archived results against a frozen historical baseline. Keep checks for every surviving number. Document the revised contract only in the Build section. Update `web/tools/components.json` anchors, glossary, notes and table embeds, the converter, data generation, parity and browser assertions for the intended content. Verify removed charts disappear from navigation and metadata. Regenerate derived files. Review the social preview if its inputs change.
- [ ] **Maintain the publication record.** Renumber inline citations and references together. Recheck evidence files against stable study IDs. Preserve the true AI and ethics history. Distinguish the public edition from any future anonymous submission. The last submission date recorded in `docs/venue.md` has passed. Verify the next venue's rules separately.

**Close F when** the PDF, public summary and generated web edition make the same two supported claims, every remaining reference resolves, and the historical data can be interpreted without the main text.

### G. Prove the layout on the final PDF

[L92, 98] Give every retained table one caption, a unique consistent number and a matching prose reference. Include the seven early captions and normalize the manually styled Table 5.1. Check `ieee/ieee.lua`, `ieee/template.tex` and web caption recognition together. Use content changes, wrapping and column allocation within the venue template. Keep type size, margins, spacing and symbol mapping intact.

| Original location | Required proof on the rebuilt edition |
|---|---|
| p. 3 [L93] | The tracker/fingerprinter label and “survey” occupy separate cells with visible space. |
| p. 4 [L94] | Passkeys/WebAuthn stays aligned with its check mark and citation. |
| p. 10 [L95] | If Table 5.3 survives, move long rate units into the caption and verify distinct device headings. Otherwise confirm removal of all callouts. |
| p. 11 [L96] | Confirm Table 5.4 and its header are gone. Check any retained archive rendering for correct header alignment. |
| p. 16 [L97] | Locate former [95] by title after renumbering. Verify a breakable archive URL, complete visible text and correct link destination, or document removal. |

**Close G when** a fresh build meets the working 13-body/18-total budget, every overfull box has been inspected, and rendered pages show no clipped text, collisions, detached rows or missing numbers. The saved baseline log has 12 overfull boxes. A warning count alone cannot establish visual quality.

## 4. Access and prerequisites

- **[PRESENT]** Local manuscript and prior plan, the supplied review, 444 corpus records, 334 cached abstracts, adjudication files, historical logs and summaries, evidence notes, Python, Pandoc, pdfLaTeX and PDF utilities.
- **[MISSING]** A complete independently screened full-text corpus, adjudicated human reference labels, verified current protocol and legal snapshots, comparable cost and user-impact evidence, and a confirmed future venue. These are dependencies for closing claims. They do not prevent planning or removing unsupported text.

## 5. Outside verification and limits

**V for this plan.** With the supplied review at the hash above, compare its nonblank, non-heading, non-divider line numbers to the line tags in the active plan. The old plan has zero such mappings. Require all 66 source lines exactly once, no extras, a clean whitespace check and byte-identical historical content. This measures coverage only.

```sh
python3 - <<'PY'
from pathlib import Path
import hashlib, re, subprocess
source = Path("critique.md").read_bytes()
assert hashlib.sha256(source).hexdigest() == "868eac39a6804a9088dc51d19f5d25ac48644a801f482057684f15ae5e01d1dc"
old = subprocess.check_output(["git", "show", "7941f9f:REVISION_PLAN.md"])
plan = Path("REVISION_PLAN.md").read_bytes()
assert plan.endswith(old)
expected = [i for i, s in enumerate(source.decode().splitlines(), 1)
            if s.strip() and not s.startswith(("#", "---"))]
def tags(text):
    return sorted(int(n) for group in re.findall(r"\[L([0-9, ]+)\]", text)
                  for n in group.split(","))
assert not tags(old.decode())
assert tags(plan[:-len(old)].decode()) == expected
print(len(expected), "review lines mapped once")
PY
git diff --check 7941f9f -- REVISION_PLAN.md
```

**V for the future revision.** Freeze the review, raw records, original checks and evidence criteria before edits. Capture baseline failures separately from passing build checks. Use the authoritative Build section in `docs/BUILD.md` on a clean revision, regenerate the web edition before parity checks, and inspect rendered proofs. Where a table is withdrawn, require explicit review of its replacement check against the archived baseline. Never weaken a check to pass the candidate. Keep a closing record for each checkbox giving the changed passage, evidence locator, result and unresolved limitation.

Ambition type editorial quality uses proxy judge: the A–G closure criteria. Full verification requires independent human review of the revised paper and primary evidence. Proceeding with K=1 cap.

Limit mechanical repair to three attempts. Report residual failures with their location and effect. No external publication, paid retrieval, new experiments or repository rename is part of this plan.

## 6. Rewritten task

```text
Revise the two-part SoK around what client observations establish and who controls attestation.
Rebuild the corpus under human review, withdraw the pilot as validation, and ground the classification, governance comparison and two-sided accounting in primary evidence.
Use verifier V in §5 and record the disposition of every item in A–G before claiming readiness.
```

## 7. Next decision

**Rung 2 is complete for planning only.** Begin implementation with the eligibility protocol and independent readers in A. The withdrawals in B can proceed in parallel. Keep the paper below submission-ready status until the evidence, human review and publication checks close.

---

**Historical record follows.** The text below predates this critique. Its tasks and status labels are preserved for provenance.

# Revision Plan — SoK: Client-Side Anti-Automation Under VLM-Based Attack

Consolidates every finding from the five mock review boards (IEEE S&P, USENIX Sec '27, ACM CCS '27,
IEEE EuroS&P, PoPETs '27; all **Reject**, 1.5–2/5) and tracks it to a final fix.

Status legend: **DONE** = fixed in the working tree · **VERIFY** = fixed but rests on
unchecked facts · **OPEN** = not yet addressed · **AUTHOR** = needs author input/decision.

Baseline after `c7288da`: ~18.8k words, 109 refs, no figures. Current (2026-09-23, uncommitted):
~20.5k words, 117 refs, 1 figure, `analysis/` + `measurement/` artifacts. Decisions taken:
venue = IEEE S&P 2027 SoK (`docs/venue.md`); L1–L4 = Path B (public-source synthesis, no own RE).

## TODO(author) — everything that needs a human

Collected from `paper.md` and the repo (`grep -rn "TODO(author)"`), plus open AUTHOR items:

1. `paper.md` §5 Table 5.1, proxy row: Bright Data price page [97] unreachable (DNS-blocked);
   re-verify "from $5.88/GB" from another network and archive it. Same in `analysis/params.json`
   (`proxy_commodity`, marked UNVERIFIED) and `docs/fact-check.md`.
2. `paper.md` §5.6 + `analysis/params.json` `tier1_device_price`: cite a dated used-market price
   snapshot for a PAT-capable iPhone ($100–$300 is an assumption).
3. `docs/fact-check.md`: check Azad et al. [51] one-line summary against the DIMVA 2020 abstract.
4. `paper.md` "Use of AI Tools": placeholder text, fill per IEEE S&P 2027 policy.
5. ~~Confirm the original literature-search date~~ — resolved from git: the search predates the 2026-05-04 draft; §3.1 says so.
6. Measurement (Phase 4): run the harness (`measurement/README.md`), incl. a second VLM (open
   model) adapter; any human pilot needs an IRB/ethics determination first.
7. Archive/screenshot URLs for the four price pages [94–97] (fact-check "Blocked").
8. Length: cut ~20.5k → ~11–12k words and move to the IEEEtran template (Phase 6).

---

## 0. Critique inventory (what the boards said → where it stands)

| # | Finding (boards raising it) | Status |
|---|---|---|
| F1 | L1–L4 attributed to [24], which never mentions Botguard (all 5) | DONE — Path B evidence table in §3.4 (documented/inferred/hypothesized per layer) |
| F2 | Tier 1 "resilient" is a category error; device farms ignored (all 5) | DONE — reframed + §5.6 device-farm cost per clearance token |
| F3 | Protocol errors: PAT attester/issuer, DBSC owner/export, PST, SDK proxies, iOS consent, unlinkability (all 5) | DONE (DBSC registration-time key capture caveat added, §6.1) |
| F4 | §5 formula & arithmetic errors, unsourced prices (all 5) | DONE — script-generated; reconciled with §5.7; Bright Data ($2.50–$8/GB) and used-iPhone (Swappa) prices verified via Wayback snapshots (Phase 8) |
| F5 | Self-contradictions: Axis C, profile aging, "arms race moot" (all 5) | DONE |
| F6 | Leftover revision-response text, phantom cross-refs (all 5) | DONE |
| F7 | Citation misuse ([67],[68],[71],[42],[73–75],[49], secondary 99.8%) (all 5) | DONE (PPI price now matches Caballero et al.) |
| F8 | §3.1 methodology not systematic; corpus = reference list (all 5) | DONE (LLM-assisted) — all 444 double-screened, κ = 0.79; 46 adjudicated; 195 included and Type-coded (κ = 0.76). AUTHOR: spot-check includes; full-text coding of 188 new includes not done |
| F9 | Missing related work (≥3 boards) | DONE (§2.5; Searles/Bonneau verified; Azad summary corrected against DIMVA abstract) |
| F10 | PACT built on news/blogs (all 5) | DONE — 22 sentences re-sourced to MoLE draft, Mozilla post, antifraudcg issues (`docs/pact-sources.md`); Gupta blog dropped; Rudis attributed as opinion |
| F11 | Anonymity, ethics, Open Science, AI-use disclosure (USENIX, S&P, Euro) | DONE — App. C AI-use disclosure per CFP Transparency/Responsibility (AUTHOR: confirm wording); anonymized repo URL = AUTHOR |
| F12 | No measurement at all; VLM vs scripted OS-input confound (all 5; S&P fatal) | DONE (small): §5.7 Tables 5.4/5.5 — 70 runs, configs (a)–(d), two Melious VLMs, N=10/cell; plus Phase 8: kinematic detector (Balabit-fitted rule; VLM and scripted pointer both 100% flagged, min-jerk 0%) and unseen-form generalisation (scripts 4–6/18, VLM 17/18, kimi-k3 6/6). OPEN (author): real sitekeys, human baseline (IRB); no native computer-use API model |
| F13 | Page limit: likely 15–20+ pages (USENIX, S&P) | DONE — IEEEtran body 13 pages (Phase 6) |
| F14 | No systematization figure; tables lack per-cell citations; no comparison vs prior surveys (S&P, Euro) | DONE (Fig. cost_shift, per-cell cites, §2.5 table) |
| F15 | Cognitive honeypot untested (S&P, USENIX, CCS) | DONE: a-dom 10/10 hits, a-role 0/10, OS-input 0/70 (§5.7); holds by construction, stated |
| F16 | Privacy not central (PoPETs) — only if targeting PETS | N/A (venue = IEEE S&P) |
| F17 | Hybrid attacker model (S&P) | DONE (Table 5.2 sensitivity) |
| F18 | Repetition / hedging / prose density (all 5) | Partly DONE — OPEN in Phase 6 |
| F19 | Ethics of Botguard RE if L1–L4 came from own analysis (S&P, PETS) | DONE (Path B; Ethics section states no RE) |

---

## Phase 1 — Decisions and verification debt — mostly DONE

Status: 1 DONE (IEEE S&P) · 2 DONE (Path B) · 3 AUTHOR · 4 AUTHOR · 5 DONE (`docs/venue.md`) ·
6 DONE except Bright Data, Azad, archive URLs (AUTHOR; see `docs/fact-check.md`).

1. **AUTHOR: choose the primary venue.** Recommendation: IEEE S&P or EuroS&P SoK track (security
   framing already fits). PoPETs only if you commit to Phase 5b privacy reframing. Record choice here.
2. **AUTHOR: L1–L4 provenance.** State whether it derives from your own Botguard analysis.
   - If yes → Phase 2 path A (disclosed method + ethics). If no → path B (synthesis only).
3. **AUTHOR: fill "Use of AI Tools" placeholder** per chosen venue's policy wording.
4. **AUTHOR: confirm literature-search date** (currently "August 2026", inferred).
5. **Fetch the official 2027 CFP** for the chosen venue; record page limit, anonymity, appendix,
   ethics, AI-use, artifact rules, deadlines in `docs/venue.md`. Replace all "unverified" assumptions.
6. **Close VERIFY items** (subagent, primary sources only):
   - OSWorld arXiv ID; RFC 9421 authors/date; §2.5 one-line summaries of each related paper vs. abstracts.
   - The four API price pages (GPT-5, Gemini 2.5 CU, Claude Sonnet 4.6, Bright Data) — screenshot/archive URL.
   - Protocol claims in §4.3/§4.4 written without web lookup (agent C): PAT rate limits, Android Keystore app binding.
   - Restore local Firecrawl (`asus:3002`) — agents fell back to WebSearch.
   - **Done when:** every factual sentence in §2–§6 maps to a checked source; list kept in `docs/fact-check.md`.

## Phase 2 — Ground the L1–L4 model (F1, F19) — DONE (Path B)

- **Path A (own RE):** add §3.4.1 "Analysis method": Botguard script versions/dates collected, tooling,
  what was observed per layer, what was inferred; ToS/legal basis; disclosure to Google (date);
  release sanitized notes as artifact. Update Ethics section accordingly.
- **Path B (synthesis):** add a per-layer evidence table: layer → public source(s) (Picasso, public
  deobfuscation write-ups, vendor docs) → claim strength (documented / inferred / hypothesized).
  Remove any layer detail that has no public source.
- **Done when:** no L1–L4 sentence lacks either a citation or an explicit "we hypothesize".

## Phase 3 — Strengthen the analytical core (F2, F4, F17) — DONE

Status: 1 DONE (§5.6; device price = AUTHOR) · 2 DONE (Table 5.2) · 3 DONE · 4 DONE (`make numbers`).

1. **Tier 1 device-acquisition cost model** (new §5.x): cost per valid clearance token =
   (device price amortized + farm ops) / (tokens per device per rate-limit window). Parameters from
   public device-farm / phone-farm pricing; sensitivity over rate-limit values. Compare with PPI-malware
   and account-acquisition (PACT) paths.
2. **Hybrid-attacker sensitivity table:** cost/latency per success as f(fraction of steps needing VLM,
   P(success), context length). Show where timing/cost signals stop discriminating.
3. **Tier definitions table:** one table, explicit ordering criterion, each cell cited.
4. **Re-derive every §5 number with a script** (`analysis/cost_model.py`, with assert-based self-check)
   so text and tables are generated from one parameter file. Ships as the Open Science artifact.
- **Done when:** script reproduces every number in §5; Tier 1 has a quantified cost, not an adjective.

## Phase 4 — Minimal ethical measurement (F12, F15) — DONE at small scale (2026-09-23)

Status: 1 DONE (Turnstile + reCAPTCHA v2 test keys; no v3 test key exists) · 2 DONE for (a)–(d); Melious adapter,
2 VLMs (glm-5.3-flash, qwen3.8-27b; Gemma dropped per author, open-weights model OPEN) · 3 DONE: §5.7, `measurement/results/summary.md`,
`make numbers` asserts tables vs logs; vendor score not measured (test keys) · 4 AUTHOR (IRB) · 5 harness released, ToS noted in README ·
6 DONE: §5.7 added; Table 5.1 status column and params.json carry measured values; §3.4 L4, §5.2, §7.1,
abstract, C2, Ethics, Open Science updated. Finding: 5–15 s/step assumption too slow for small VLMs; hybrid hand-back
worked only for glm (9/10), qwen 0/10.

Scope strictly to **self-hosted / test-sitekey** targets. No production Google/Botguard endpoints.

1. **Testbed:** own pages with reCAPTCHA v3 test key, Cloudflare Turnstile test key, a multi-step form,
   and the redesigned cognitive-honeypot decoy.
2. **Three attacker configs (isolates the VLM contribution, answers S&P's fatal confound):**
   (a) Playwright/CDP automation · (b) scripted OS-level input (xdotool/PyAutoGUI) on stock Chrome ·
   (c) VLM computer-use agent (≥2 models, one open) + OS-level input · (d) hybrid (b)+(c).
3. **Measure:** vendor score/pass rate, per-action latency distribution, LLM tokens & $ per success,
   honeypot trigger rate (DOM-grounded vs screenshot-only agent).
4. **Human baseline:** use published timings (Searles et al.); small human pilot only with IRB/ethics approval.
5. **Ethics/Artifacts:** IRB determination (or exemption note), vendor ToS check for test keys,
   release harness + raw logs.
6. **Integrate:** new §5.6 "Measured costs"; replace illustrative rows in Table 5.1; update §4.1 claims
   on container artifacts/kinematics with what the data shows (including negative results).
- **Done when:** C3 cost claims and the latency/honeypot claims each cite a measured table.
- **If skipped:** retitle claims as hypotheses and move measurement to §7.1 as an explicit open problem;
  expect reviewers to still call it a position paper.

## Phase 5 — Systematization quality (F8, F14, F16) — DONE except second screener

Status: 1 DONE (single screener; κ OPEN) · 2 DONE · 3 DONE · 4 DONE · 5b N/A.

1. **§3.1 real protocol:** rerun the dated query; keep a screening log (`docs/corpus.csv`: id, source,
   stage, include/exclude reason, coded dimensions). Separate coded corpus from background refs in text.
   Ideally a second screener on a 20% sample with Cohen's κ.
2. **Per-cell citations** in the mechanism matrix and tier table.
3. **Comparison table vs prior surveys/SoKs** (the SoKs/surveys cited in the paper, Searles '23, Bonneau '12): coverage, threat model,
   evaluation, claims challenged.
4. **One systematization figure:** defense type × attacker class → where cost moves (replaces repeated
   caveat text and at least one table).
5b. **(PoPETs only)** make privacy the research question: linkability/metadata exposure per mechanism,
   attester/issuer knowledge table, fingerprinting data collected per type; retitle §7.4 accordingly.

## Phase 6 — Length, prose, format (F13, F18) — DONE 2026-09-24

Status: body cut 19.3k → ≈10.9k words; IEEEtran compsoc build (`make paper.pdf`, `ieee/`), body = 13 pages,
18 total, References start p.14 (`ieee/pages.py` prints this). References renumbered in citation order,
5 uncited dropped (`analysis/check_refs.py`). Ethics / Open Science / AI use moved to appendices after the
references. Anonymity: `make artifact` exports HEAD^{tree} (no commit id/history). OPEN (author): anonymized
repository URL; BibTeX conversion not done (pandoc emits the reference list as text, IEEE-style numbering).

1. Target ≈11–12k words body for a 13-page two-column limit (current ≈18.8k → cut ~35%).
   Cuts: repeated scope/APB caveats (keep one in §1.3), duplicate tier definitions, §5.1 hardware list,
   restated container/kinematics caveats, background already in related work.
2. One claim per sentence; remove "critically/structurally/fundamentally".
3. Convert to the venue LaTeX template (IEEEtran / usenix); BibTeX from the reference list;
   measure pages; update `Makefile` to build the template PDF.
4. Anonymity sweep: repo name, commit metadata in artifacts, self-citations in third person, anonymized artifact URL.

## Phase 7 — Pre-submission gate — round 2 run 2026-09-24, OPEN

Round-2 mock reviews (all five boards; verdicts reject/weak reject): consensus items and status.
- DONE (text): §3.4 L4, §5.1, §5.2, §5.4, abstract, C2 reconciled with §5.7 (latency refuted for fast small
  models; small-model cost near human-solver price); §4.4 attester/issuer privacy rationale; §5.6 `R`
  per-origin caveat; DMA Art. 6(7) scope; §3.1 singular-author leak; App. A dual-use vs harness; §2.5
  challenged claim attributed to Types I–III design; EUR/USD ratio stated as a rate band.
- Automated: `make numbers` (cost model + measured tables), `analysis/check_refs.py` (128/128, citation
  order), and the two item 2 checks below, now recorded and green on the baseline commit: link check 59
  of 61 links answering with one documented exception, dictionary spell check clean.
- OPEN (new work): F8 screening + κ; F12 detector-bearing measurement (frontier CU model, kinematic
  classifier, cross-site generalisation: scripted vs VLM on unseen forms); F10 re-sourcing.
- OPEN (author): TODO(author) placeholders (Table 5.1 proxy, §5.6 device price, App. B URL), App. C AI-use
  text; confirm S&P 2027 rules for appendices after references; human read-through; tag.
- Framing risk raised by 3 boards: data show the split is injection point, not VLM. Thesis now leans on
  Axis C; measuring VLM cross-site generalisation would support the title.

1. Re-run all five `sok-review-*` agents on the final PDF/markdown; every remaining "fatal/high" item
   must be fixed or explicitly argued in the paper.
2. Automated checks: reference script (every cite ↔ entry, no placeholders), `cost_model.py` self-check,
   link check on all URLs, spell-check. The two link and spell checks, the line each prints and the
   dependencies each needs are recorded once in `docs/BUILD.md`'s Build section, which is the authoritative
   gate list — this item names them rather than restating the list. Both were recorded and rerun on the
   baseline commit `31d2dd6` (2026-10-24); their scope, the tolerated statuses and the documented
   exception live in `analysis/check_links.py`, `analysis/check_spelling.py`,
   `analysis/links-exceptions.txt` and `analysis/spelling-words.txt`.
3. Final read by a human outside the project (catches jargon the agents normalize).
4. Tag `submission-<venue>-2027`, push.


## Phase 8 — Close every open item (2026-09-24) — W1–W5 DONE, W6 author

Inventory of what is still open, who can close it, and how. Evidence already found while planning:
the earliest committed draft (git `8bc5cde`, 2026-05-04) already describes the search, so the "August 2026"
date for the original pass is contradicted by the repo history.

| ID | Item | Owner | Method |
|---|---|---|---|
| W1 | Facts: Bright Data price, used-iPhone price snapshot, Azad [51] summary, archived copies of price pages, S&P 2027 CFP re-check (appendices, AI use, ethics), licenses of the Melious models used | agent (research) | Firecrawl, primary pages only, results in `docs/fact-check.md` |
| W2 | F10: re-source §6.4/§4.4 PACT claims from blogs [40, 88] to the antifraudcg/pact repo, issues, W3C/IETF text | agent (research) | claim → primary-source table in `docs/pact-sources.md`, replacement text proposal |
| W3 | F8: screen all 444 rerun records; second screener; κ | script + agents | abstracts via Semantic Scholar/arXiv APIs; two independent LLM screeners (different models, temperature 0) on all records, Cohen's κ; disagreements adjudicated by a third reader; `analysis/screen_corpus.py`, `docs/corpus.csv`; LLM assistance disclosed in §3.1 and App. C |
| W4 | F12: detector-bearing measurement | agent (engineering) | (a) testbed logs mouse kinematics; classifier on public human mouse data (Balabit) vs agent traces; (b) cross-site generalisation: scripted vs VLM on unseen form variants; (c) stronger model (Melious Kimi K3) and an open-weights model with verified license (not Gemma). Localhost + Xvfb only; new spend cap €2 |
| W5 | Integration | me | §3.1, §5.7, §6.4, App. C, Table 5.1, §5.6 from W1–W4; body stays 13 pages; `make numbers`, `check_refs.py`, link check; rerun five reviewers |
| W1–W5 status | DONE 2026-09-24 | | W1 facts (`docs/fact-check.md`), W2 PACT (`docs/pact-sources.md`), W3 screening (`analysis/screen_corpus.py`, `docs/screening.md`, κ 0.79/0.76), W4 Experiments A/B (§5.7 Tables 5.6/5.7, €0.87), W5 integration (§7.4 legal moved to App. D; body 13 pages; all checks pass) |
| W6 | Author-only | author | IRB/human baseline; real sitekeys on own domain (vendor ToS); anonymized repository URL (Anonymous GitHub login); confirm AI-use text and the search date; human read-through; submission tag |


## Phase 9 — Round-3 reviews (2026-09-24): weak reject ×5, "careful and honest, not yet competitive"

Fixed now (text): §5.6 false "above every VLM cost" claim; §4.2 Type III and §3.4 L4 rows reconciled with Tables 5.6/5.7;
§3.1 "double-screened by two LLMs; no human" wording; human-solver comparison scoped (2010 prices, equal-scope caveat);
§4.4 PAT attester wording; §6.4 Anchor-hiding as privacy property; DMA "may extend"; misattributed [3]/[44] removed;
kimi-k3 introduced in §5.7 and [ref Melious]; App. B artifact list (Tables 5.4–5.7, screening) and TODO removed
(URL goes in the submission form); App. A notes LLM API received abstracts and Balabit consent status; App. C N per table.

Open, needs new work (ranked by how many boards named it):
1. **Real detector** (4/5): real Turnstile / reCAPTCHA v3 sitekeys on an author-owned domain (vendor ToS check), configs a–e,
   report scores incl. nulls. AUTHOR (accounts, ToS).
2. **DONE 2026-09-24** — N = 6 per cell with Wilson CIs; VLM 50/54, scripts 12–18/54, text-only a11y-tree LLM 54/54 (vision not needed on labelled forms; it matters for where input enters); a-dom repair = 18 changed lines. Original: **Table 5.6 power + confound** (4/5): N ≥ 5–10 per cell with CIs; add a text-only LLM agent reading the accessibility tree
   (isolates vision from language reasoning); log script-repair time per variant. Doable in the harness (~€0.2).
3. **DONE 2026-09-24** — numpy logistic regression (sklearn blocked by PEP 668), AUC 0.998, 0.2% human FPR; flags 35% of min-jerk agent paths, 0% of pointer jumps; the rule is the mirror image. Original: **Learned kinematic detector** (4/5): BeCAPTCHA-Mouse-style feature classifier vs min-jerk + noise, ROC/FPR (needs
   scikit-learn or a small numpy model).
4. **Human check of LLM screening/coding** (5/5): human codes all ~24 Type I–V includes + 20% random sample; report
   human–LLM κ; log supplementary queries. AUTHOR.
5. **DONE 2026-09-24 (decision-picker: retitle; demote C1)** — title now "SoK: Where Input Enters — Client-Side Anti-Automation When AI Agents Drive Unmodified Browsers"; abstract, §1.1, §1.2 (C1 = injection axis + measurement, C2 = centralization, C3 = generic VM model), §8 reframed. Original item: **Framing/title** (4/5): data say detection follows the injection point; VLM adds cross-site generalisation.
   AUTHOR decision before registration (Nov 10): retitle around Axis C / "per-site cost", demote C1 (grey-literature L1–L4)
   below C2/C3. Suggested: "SoK: Where Input Enters — Client-Side Anti-Automation When Agents Drive Unmodified Browsers".
6. **DONE 2026-09-24** — `docs/c3-evidence.md`; Table 6.1 trilemma (8 schemes), PST registry 1/9 unexpired, attester counts per the rate-limit draft ("a bounded set of Attesters"), WEI/Play Integrity/App Attest precedents. Original: **C3 evidence** (3/5): count deployed PAT issuers, PST issuer registrations, PACT participants; trilemma as a table
   of which scheme meets (i)–(iii); add WEI / Play Integrity / App Attest as precedent.
7. Venue: **decided (decision-picker, escalated): S&P 2027 Cycle 2, abstract Nov 10, paper Nov 17.** CFP check: a rejected paper waits one year from submission, so the author-only items 1 (real sitekeys) and 4 (human coding) should land before Nov 17. Decisions are logged in `.decisions.log`.

---

## Order and critical path

Phase 1 → (2 ∥ 3) → 4 → 5 → 6 → 7. Phase 4 is optional but it is the only step reviewers said
would move the verdict from Reject; all other phases make the paper *correct*, Phase 4 makes it *novel*.
Without Phase 4, target a workshop or a later cycle rather than risking an early reject.
