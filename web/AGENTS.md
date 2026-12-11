# Web edition (public build)

- `app/src/content/_article.mdx`, `chapters/`, `bibliography.bib`, `assets/data/cost_shift.json`, `app/public/assets/figures/` and
  `app/public/assets/` are GENERATED from `../paper.md` by `python3 -I tools/paper_to_mdx.py`. Never edit them by hand;
  change `paper.md`, `tools/components.json` or the converter.
- Hand-written sources: `tools/`, `patches/`, `app/src/styles/web-edition.css`, `app/src/content/embeds/*.html`,
  `app/plugins/rehype/web-edition-tables.mjs`, `app/src/scripts/web-edition/`.
- Template-owned files carry local patches in `patches/`; re-apply with `tools/apply_patches.sh`. See `../docs/web-edition.md`.
- Public at https://tomabel.ee/disclosures/why-vlms-break-client-side-anti-fraud/ (base path set in `app/astro.config.mjs`):
  every URL must be built from `import.meta.env.BASE_URL` or the runtime's own location, never `/x` from the host root.
  The author's name comes from the `**Author:**` line of `../paper.md`; the author's profile URL, date, licence and links come from the `publication` block of `tools/components.json`.
- No telemetry, analytics, external CDN or font loads. Export `ASTRO_TELEMETRY_DISABLED=1` in every npm invocation.
- Embeds use the shared runtime: `Embed.mount('d3-name', setup)`; verify with `npm run check:embed`.
