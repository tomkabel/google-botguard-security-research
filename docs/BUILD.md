# Build, gates and repository layout

## Build

Run from the repository root. The following results were observed on the December working revision. The PDF uses Pandoc 3.8 or later, the unchanged IEEEtran template, two pdfLaTeX passes and Poppler. A fresh build prints the page line. An incremental build can skip it. The working limits come from the historical venue. A future venue remains unconfirmed.

| Command | Result or expected final line |
|---|---|
| `make` | `8 pages total; References start on page 7 (body limit 13, total limit 18)` |
| `make numbers` | Runs the next three checks in order |
| `python3 analysis/cost_model.py` | `accounting OK: symbolic comparison, no estimated market prices` |
| `python3 analysis/screen_corpus.py audit` | `pilot OK: 444 records, 195 includes, 46 screening and 14 coding disputes reconciled` |
| `python3 measurement/analyze.py --check-archive` | `archive OK: 405 unique runs, historical rows and frozen files match` |
| `python3 analysis/check_refs.py` | `38 cited, 38 entries; missing []; uncited []; duplicate []; placeholders []` |
| `python3 analysis/check_links.py` | `link check OK: 19 links in paper.md - 19 answered, 0 tolerated, 0 documented exceptions, 0 unexpected failures` |
| `python3 analysis/check_spelling.py` | `spell check OK: 0 unknown of 5395 prose words checked` |
| `make web` | Regenerates MDX and bibliography, copies the PDF and builds Astro into `web/app/dist/` |
| `make web-check` | `web check OK: 38/38 citations matched, 45/45 section headings matched, 0 unsourced numbers` |
| `make web-verify` | `base-path check OK` |

The link check needs lychee. Its network-dependent status counts can vary. The spelling check uses /usr/share/dict/american-english plus the project word list. It excludes the bibliography. The reference report must have empty discrepancy lists.

The pilot audit joins both original adjudication CSVs to the merged corpus and the label-only export. It requires no API or abstract cache. For a local blinded reading file, `python3 analysis/screen_corpus.py blind` uses the ignored original abstracts and writes `build/blind.jsonl`. No human decisions are generated. The archived search replay exports to build separately and never overwrites the pilot.

The archive check replaces the former live measured-table check. The legacy flag remains an alias. Original rows are frozen against 7941f9f. Checksums cover the logs, original summaries, adjudications, corpus and row fixture. The analysis recomputes base, variant and repair cells. It uses saved motion scores because the third-party traces are outside the archive. See [the reconciliation](../measurement/ARCHIVE.md).

The web build uses Node 24 and the lockfile. It installs local dependencies with npm ci if absent. Telemetry stays disabled. Run the build before parity and browser checks. Parity reads the existing output. Chromium captures all requests to a temporary local mirror and checks the metadata, PDF, table captions and absence of retired charts. Use `make web-dev` for local preview and `make web-preview` after conversion if the title, author or date changes. Compare the card with `node web/tools/make_preview.mjs --check`.

`make clean` removes the PDF, build/paper.* and build/artifact.zip. `make artifact` exports the committed HEAD tree including docs, analysis, measurement, ieee, Makefile and manuscript. It excludes local edits and caches. This named public archive is unsuitable for anonymous submission. The publication workflow can push a sync branch on main. Building locally does not publish.

## Repository layout

The canonical manuscript is [paper.md](../paper.md). The IEEE filter and template live in ieee/. The converter and component anchors live in web/tools/. Generated content stays untracked except for the social preview. The [web history](web-edition.md) describes the template patches and publication arrangement.

## Status

Selective review under revision. See [the disposition of the December review](revision-status.md) and [the review protocol](review-protocol.md).

## Abstract

A travel agent may have permission to find a train while lacking permission to buy a ticket. What could a website learn about that distinction from a click, a signature or an anonymous token? This selective review separates the interface that delivers input from the information an agent reads, the decision maker and the scope of a user's instruction. A change of controller can leave the delivery interface unchanged. We then compare who admits participants, who can refuse a request and what a user can contest. In the proposed MoLE architecture, one Moderator can decide which of many sources of evidence count for a service. Other services can choose independently. The European Digital Identity Wallet illustrates how public rules can constrain admission and preserve alternatives. These differences locate discretion in the designs. They do not measure market concentration or the effectiveness of deployed detectors.

## Keywords

Client-side anti-automation, browser accessibility, delegated agents, Privacy Pass, attestation governance

## Changelog

### December 2026 working revision

Retained the server-side continuity appendix from ced1827. The pilot is archived. The analysis now separates delivery, authorization and admission, and the web edition uses three numbered tables. Earlier entries describe their respective editions.

### v3.1 — Logic-Check Revisions (2026)

- Added an explicit definition of *input synthesis* and a concrete hypothetical attack scenario to Section 1.4, per logic-check feedback.
- Replaced the fractional "Tier 2/3" resilience label with three mutually exclusive tiers (1: input-modality-independent/hardware-anchored; 2: degraded, cost-shifted but not eliminated; 3: operationally substituted), and updated all cross-references (Sections 3.2, 3.4, 4.2).
- Nuanced "sole binding economic constraint" claims: residual detection surfaces (containerization artifacts, orchestration-layer kinematics) are now explicitly acknowledged in Sections 3.2 and 4.2.
- Qualified Section 5 economic claims (VLM cost-deflation trajectory, proxy-market price bands, state-orchestration net savings) with sourcing caveats; anchored the proxy-market structure to [76].
- Restored full citation integrity: all 85 bibliography entries are now cited inline at claim-supported locations (previously 32 were uncited orphans).

### v3.0 — Self-Contained Consolidation (2026)

- Inlined the bibliography (85 references, deduplicated and renumbered) into `paper.md`; removed the external `notes/bibliography.md`.
- Removed stale planning/review artifacts (outline, QA report, content audit) and orphaned figures that no longer matched the manuscript.
- Removed machine-local agent-tooling cruft and compiled binaries from version control; collapsed agent context to `AGENTS.md`.

### v2.0 — SoK Pivot (May 2026)

Rewrite from the v1.0 predictive/empirical draft into an analytical two-part SoK: removed fabricated calculus and engineering-hour estimates; expanded the reference base.

### v1.0 — Initial Draft (2024)

Original predictive/empirical draft. Superseded.

### v0 — BotGuard write-up (September 2021)

The repository started as my 2021 BotGuard token-portability write-up, on an earlier GitHub account of mine. It was later transferred here, which is why its creation date is older than this account.

---

*This repository hosts an academic Systematization of Knowledge (SoK) paper. The work is analytical and comparative, with its own measurements taken on a self-hosted testbed (§5.7). It contains no empirical measurements of live production systems, no reverse-engineered proprietary code, and no novel attacks or defenses.*