# Web edition

Interactive web edition of `../paper.md`, built on the research-article-template (Astro, MDX, D3). The web
content is generated; `../paper.md` stays the only manuscript. Published at
https://tomabel.ee/disclosures/why-vlms-break-client-side-anti-fraud/ by copying `app/dist/` into the site repo.
Full design, upgrade path and gates: `../docs/web-edition.md`. `LICENSE` is the template's (CC BY 4.0, its author's credit).

```sh
# from the repository root
make web        # converter, npm ci when needed, paper.pdf copy, npm run build   -> web/app/dist (deployable)
make web-dev    # converter, dev server on 127.0.0.1:4321
make web-check  # tools/check_parity.py against the generated content
make web-verify # serves dist under its public base path and checks it in headless Chromium (needs make web)
```

Set `ASTRO_TELEMETRY_DISABLED=1` (and `DO_NOT_TRACK=1`) in every npm invocation; the Makefile targets do.

- `tools/paper_to_mdx.py`: converter (Python 3 standard library). `tools/components.json` picks the verbatim passages
  wrapped in Note, Sidenote, Glossary and Accordion. `tools/export_embed_data.py` writes the embed data.
- `patches/` and `tools/apply_patches.sh`: local edits to template-owned files (re-apply after a template sync).
- `app/src/content/embeds/*.html`: hand-written embed sources. Everything else under `app/src/content` is generated.
