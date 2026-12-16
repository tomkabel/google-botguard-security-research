# Corpus Identity Reconciliation

**Date:** 2026-12-16  
**Package:** A.4 from REVISION_PLAN.md

## Issue

Six corpus entries in `docs/corpus.csv` carried "already cited as [N]" annotations with stale citation numbers from before the pilot withdrawal revision (commits c5422e3–e5b65db). The paper was extensively revised, reducing from ~117 to 38 references, making these annotations incorrect.

## Affected Entries

| Corpus ID | Title | Old annotation | Current status |
|-----------|-------|----------------|----------------|
| `arXiv:2603.23559v2` | CAPTCHA Solving for Native GUI Agents | cited as [30] | Not in current paper (38 refs) |
| `arXiv:2506.05982v6` | MCA-Bench | cited as [64] | Not in current paper |
| `doi:10.1109/EuroSP.2016.37` | I am Robot | cited as [19] | Not in current paper |
| `s2:7b39d9c82f5bf7444d8bf87d949c24293d45fce2` | I'm Not a Human: Breaking the Google reCAPTCHA | cited as [76] | Not in current paper |
| `s2:a03986f4f3a8739d71b1d3269c1a2259fbaef89b` | Re: CAPTCHAs—Understanding CAPTCHA-Solving Services | cited as [17] | **Now [5]** |
| `s2:ce4aacbb954ee47308e0341265c8ff1765315b4a` | Are CAPTCHAs Still Bot-hard? | cited as [29] | Not in current paper |

## Resolution

**Action taken:** Removed all stale "already cited as [N]" annotations from `docs/corpus.csv`. These 195 included works will be reconciled against the revised paper when citations are regenerated after the text settles (per package F).

**Verified match:** Only the Motoyama et al. 2010 work remains in the current 38-reference paper at [5]. The other five works were part of the CAPTCHA literature removed during pilot withdrawal.

## Notes

- The revision plan (A.4) requires verifying matches "by author, year and persistent ID" and joining "on stable IDs."
- Citation number generation is deferred until package F ("Generate citation numbers only after the text settles").
- The 162 pilot CAPTCHA records mentioned in A.3 likely include these five removed works.
- Original decisions preserved; screening labels (`include`, Type codes) remain intact per A methodology.

## Verification

Tool: `analysis/reconcile_corpus_ids.py` (created 2026-12-16)  
Result: 1/6 verified (Motoyama [5]), 5/6 not in revised paper  
Action: Stale annotations removed; corpus preserved for future reconciliation
