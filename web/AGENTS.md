# Web edition (anonymous review build)

- `app/src/content/_article.mdx`, `chapters/`, `bibliography.bib`, `assets/data/cost_shift.json`, `app/public/assets/figures/` and
  `app/public/assets/` are GENERATED from `../paper.md` by `python3 -I tools/paper_to_mdx.py`. Never edit them by hand;
  change `paper.md`, `tools/components.yml` or the converter.
- Hand-written sources: `tools/`, `patches/`, `app/src/styles/web-edition.css`, `app/src/content/embeds/*.html`.
- Template-owned files carry local patches in `patches/`; re-apply with `tools/apply_patches.sh`. See `../docs/web-edition.md`.
- Anonymous: no author names, affiliations, telemetry, analytics, external CDN or font loads. Export
  `ASTRO_TELEMETRY_DISABLED=1` in every npm invocation.
- Never push this branch (`web-edition`).
- Embeds use the shared runtime: `Embed.mount('d3-name', setup)`; verify with `npm run check:embed`.
