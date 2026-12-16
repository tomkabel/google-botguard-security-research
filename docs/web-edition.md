# December revision

The converter now publishes the numbered tables from the manuscript directly. The old figure generator, interactive charts and data export were retired with their supporting claims. The title and preview changed. The public path and original edition date remain stable. [Build](BUILD.md) describes current checks. The notes below are historical, including all earlier counts and setup instructions.

---

# Web edition: analysis and decisions (phase 1)

> **Status update, 2026-12-11.** The owner decided to publish this web edition now, fully public and under their
> name, as the primary edition of the paper. Everything below that says "anonymous", "local branch only, never
> pushed" or "after acceptance" describes the plan as written before that decision; section 11 records what was
> changed and marks the section 8 checklist item by item. Where section 11 contradicts earlier text, section 11 wins.

Scope: an interactive web edition of `paper.md`, built with `tfrere/research-article-template`
(local clone `/home/notroot/Documents/research-article-template`, HEAD `5313a10`, Astro 4.16, MDX, D3 7.9).
This file is the brief for the scaffold and converter phases. Nothing here has been built or executed; every
claim about the template comes from reading its source, and each claim I could not confirm is marked "verify".

Hard constraints this design respects:

- `paper.md` is the only manuscript. The web edition is generated from it and no generated MDX is edited by hand.
- The pandoc/IEEE build (`Makefile`, `ieee/`) and every gate in `README.md`'s Build section stay untouched.
- Anonymous submission: no deploy, no public push, no HF Space, no author names, no analytics, no third-party loads.
- No invented numbers. A number on the page comes from `paper.md` (which `make numbers` and
  `measurement/analyze.py --check-paper` already gate), `analysis/params.json`, or `measurement/results/`.

## 0. Facts that change the plan

1. **`cost_shift` is not driven by `analysis/params.json`.** `figures/cost_shift.{svg,pdf,png}` is a categorical
   5x5 heatmap (defense type x attacker class -> dominant cost category) from hard-coded constants `TYPES`,
   `ATTACKERS`, `COSTS`, `COLORS`, `GRID` in `analysis/figure_cost_shift.py`. It carries no numbers and the
   caption (paper.md line 252) says "the authors' assessment, not a measurement". `params.json` feeds only the
   §5 cost tables (5.1 to 5.3). The embed's data source is therefore those constants (section 4).
2. **The template's citation pipeline cannot reproduce the paper's `[N]` numbers.** It is `rehype-citation`
   with `[@key]`, and it runs once per MDX file (see section 3.4). Numeric styles would renumber per chapter.
   On top of that, the paper's own numbering is not first-appearance order: refs 82 to 86 are first cited in
   Appendix E (line 872) while 87 to 128 are cited earlier in the body. The converter must emit explicit anchors.
3. **The template loads third parties at runtime**: Google Fonts (`_base.css` line 1), D3 and medium-zoom from
   jsDelivr (`index.astro`, `embed-runtime.js`, `check-embed.mjs`), Plotly from cdn.plot.ly (`dataviz.astro`).
   Astro also ships anonymous CLI telemetry (verify). All must be neutralized (section 5).
4. **The GitHub remote is public** (`git@github.com:<owner>/google-botguard-security-research.git`,
   `gh repo view` -> `PUBLIC`) and `README.md` names the author. `web/` must never reach that remote
   (section 2).
5. **Local template clone has no LFS objects**: `thumb.png`, `apple-touch-icon.png`, `favicon-32.png` and the demo
   images are 130-byte Git LFS pointer files. Do not ship them. `git lfs` is not installed here.

## 1. Template settings and the value for this paper

### 1.1 Frontmatter of `app/src/content/article.mdx` (generated)

| Field | Template behavior | Value for this paper | Why |
|---|---|---|---|
| `title` | Required; `\n` makes a line break; >60 chars shrink, >100 shrink more | paper.md line 1, verbatim ("SoK: Where Input Enters ..." , 95 chars) | Verbatim; auto-balance is enough, no manual `\n` |
| `subtitle` | Shown under title; falls back to `description` | omit | Fall back to the abstract |
| `description` | Hero text and SEO meta | the abstract, paper.md line 13, verbatim, markdown stripped | Same text as the paper; its numbers are already gated |
| `authors` | List, hero "Authors" column; also builds the Cite text/BibTeX | `[{name: "Anonymous submission"}]` | Mirrors paper.md line 5; no patch needed |
| `affiliations` | Hero column, 1-based indices | omit | Column disappears |
| `published` | Date, adds the "Published" column and the year in Cite text | omit | paper.md has no date; do not invent one |
| `doi` | Hero and footer DOI block | omit | None exists |
| `template` | `article` or `paper` | `article` | See 1.2 |
| `banner` | embed file or `false` | `false` | Decorative generative banners add D3, motion and a CDN dependency for no content |
| `showPdf` | PDF button (`/<slug>.pdf`) | `false` | The canonical PDF is the IEEE build; a second, differently typeset PDF would confuse reviewers |
| `pdfProOnly` | Gates PDF on HF Pro through `postMessage` to the parent window | `false` (omit) | HF-only; with `showPdf: false` it is dead code |
| `tocExpanded` | `true`: all h3 always shown; `false`: only the active section expands | `false` | 8 sections + 5 appendices with 3 to 7 subsections each; an always-open rail does not fit the viewport |
| `tableOfContentsAutoCollapse` / `tableOfContentAutoCollapse` | Deprecated aliases | omit | Deprecated |
| `licence` (aliases `license`, `licenseNote`) | "Reuse" block in footer, HTML allowed | omit for now | paper.md states no licence; repo `LICENSE` is CC BY 4.0, decide after acceptance |
| `seoThumbImage` | OG image URL | omit | No image; `index.astro` otherwise points at a missing `/thumb.auto.jpg` (patch, section 5) |
| `links` | External link buttons (`label`, `url`, `icon`) | omit | Would be the GitHub repo, which names the author |
| `tags` | Not in the skill doc, but read by `index.astro` -> `Seo` JSON-LD keywords and `llms.txt` | the keywords of paper.md line 7, verbatim | Source is the paper |
| `affiliation` | Undocumented single-string form used by `HeroPaper` | omit | `paper` variant only |

### 1.2 Template variant

`article`. The paper has 8 numbered sections plus 5 appendices and 128 references; the sticky TOC rail,
margin Sidenotes, `Wide` breakouts and the footer reference block are all `article`-only. `paper` has a single
column, no TOC and no margin. No reason to deviate.

### 1.3 Components (`app/src/components/`)

| Component | Props / behavior | Use here |
|---|---|---|
| `Hero`, `MetaColumns`, `Toc`, `Footer`, `ThemeToggle`, `Seo` | Page chrome from `index.astro`, driven by frontmatter | Keep. Patches only in `Footer` (credit link), `MetaColumns` (HF Pro link), `Seo` (publisher), see section 5 |
| `HeroPaper` | `paper` variant hero | Unused |
| `HtmlEmbed` | `src`, `title`, `desc`, `caption`, `frameless`, `wide`, `align`, `id`, `data`, `config`, `downloadable` | The three embeds (section 4). `wide` for the cost-shift grid. `downloadable` off (pulls html2canvas/snapdom on click) |
| `Image` | `astro:assets` image, `caption`, `zoomable`, `downloadable`, `fullWidth` | Not used by default. The cost-shift static fallback is `figures/cost_shift.svg`, shipped inside the embed's `<noscript>`; `Image` would need medium-zoom from a CDN |
| `Note` | `variant` neutral/info/success/danger, `title`, `emoji` | Section 3.5: three caveat paragraphs. `neutral`/`info` only, no emoji |
| `Sidenote` | Margin aside for the block before it (>=1280 px, inline below) | Section 3.5: provenance sentences quoted from Appendix B |
| `Glossary` | `term`, `definition`, tooltip `position`, `delay` | Section 3.5: only terms the paper itself defines, definitions quoted from `paper.md` |
| `Accordion` | `title`, `open` | Section 3.5: one use (search query string) |
| `Wide` / `FullWidth` | Break out of the 664 px body column to `body-start/margin-end` / screen | `Wide` for 7-column and long-cell tables and the cost-shift embed. `FullWidth` unused |
| `Stack`, `Quote`, `Reference`, `RawHtml`, `HfUser`, `DebugGrid`, `demo/*` | Layout grid, blockquote, captioned figure, raw HTML, HF avatar, `?grid` overlay | Unused. **Do not use `Reference` for table captions**: `_layout.css` lines 172 to 192 prefix every `.reference__caption`, `Image` caption and `.html-embed__desc` with an automatic "Figure N · ", which would label tables "Figure 3 · Table 5.2". Tables get a plain `<figure class="paper-table">` (section 3.3). `HfUser` fetches an avatar from huggingface.co and is only imported by the demo chapter; delete it |

Auto figure numbering also applies to the embeds, so the three charts become Figure 1 to 3 on the web.
The paper has one figure and numbers tables by hand in captions; the web-only charts say "Interactive view of
Table 5.x" in their `desc` (web-only chrome text, not manuscript prose).

### 1.4 Embed runtime (`app/public/scripts/embed-runtime.js`)

- `Embed.mount(rootClass, setup, {deps: ['d3'], resize: 'width', lazy: true})`. `deps: ['d3']` makes the runtime
  inject a `<script>` for `Embed.d3Url` (default jsDelivr). Set `Embed.d3Url` to a vendored copy
  (`/vendor/d3.min.js`, copied from `node_modules/d3/dist/d3.min.js`). `Embed.dataBase` stays `/data/`.
- `ctx`: `root`, `config`, `files`, `data()`, `colors(kind, n)`, `labelColor`, `describe`, `rerender`,
  `animate`, `reducedMotion`, `theme()`, `signal`, `onCleanup`, `fail`. Render receives `{width, height, theme, isDark}`.
- Embed contract (checked by `check:embed`): one root div with a unique class equal to the file name, scoped CSS,
  no globals, per-instance ids, theme through CSS variables (`--text-color`, `--axis-color`, ...), colors from
  `ctx.colors()`, `ctx.describe()` text, SVG text colored with `style('fill', ...)`, nothing overflowing at 360 px.
- `lazy` mounts near the viewport; headless/print mounts eagerly.

### 1.5 Scripts (`app/package.json`)

| Script | What | Recommendation |
|---|---|---|
| `dev`, `build`, `preview` | `astro dev`, `astro build`, `astro preview --port 8080 --host` | Use. Preview binds `--host` (all interfaces): run it as `npx astro preview --host 127.0.0.1` for review, section 7 |
| `prebuild` / `banner:data` | `generate-article-anatomy.mjs` writes `assets/data/article-anatomy.json` for the banners | Harmless, unused with `banner: false`; gitignore its output |
| `check:embed` | Headless-Chrome embed checker, flags `--all`, `--data`, `--config`, `--frameless`, `--banner`, `--widths`, `--out` | Use; needs a local D3 patch (`D3_URL`) |
| `export:pdf` (+ `--theme`, `--format`, `--margin`, `--wait`, `--filename`, `--book`), `export:pdf:book(:simple)`, `export:images` | Playwright PDF/PNG of the built site | Phase 2 keeps only `export:pdf` and ran it once as a check (section 10.5). The PDF is a convenience print of the web page, not a submission artifact: the IEEE PDF stays canonical. Book and image exports are removed from `package.json` |
| `export:latex` | pandoc `--citeproc` over the concatenated MDX plus `bibliography.bib` | Kept and run once as a check (section 10.5), with a local patch so it flattens the generated MDX. Not a submission artifact: the IEEE LaTeX build already exists |
| `og:sync` | Rewrites README `thumbnail:` with a `*.hf.space` URL | Never (HF only) |
| `sync:template`, `:dry`, `:force` | Section 2 | Dry-run first, always |
| `latex:convert`, `notion:import` | Importers | Unused |
| `release:patch/minor/major` | Edits version, CHANGELOG, creates a local git tag | Do not run |
| new: `convert`, `check:web` | Ours (section 3, 6) | Added as new keys; the sync merge only overwrites keys the template defines |

### 1.6 Astro config (`app/astro.config.mjs`, protected from `sync:template` unless `--force`)

| Setting | Template | Recommendation |
|---|---|---|
| `site` | from `process.env.SPACE_ID` -> `*.hf.space` | Leave unset (no `SPACE_ID`) |
| `integrations: mermaid` | astro-mermaid; no hard-coded URLs found in its source | Remove: the paper has no mermaid diagram |
| `mdx`, `svelte` | MDX required; Svelte only for the demo Trackio | Keep `mdx`; `svelte` removable, harmless |
| `sitemap` | `@astrojs/sitemap` | Remove (verify it self-skips without `site`) |
| `generateLlmsTxt` | writes `/llms.txt` | Remove while anonymous: a crawler hint file has no use for a private review build |
| `compressor` | gzip only | Keep |
| remark `remarkMath` + rehype `rehypeKatex` | `$..$` math | Remove: the paper has no math (formulas are code fences) and has 32 lines with `$` currency. The converter also escapes `$` as `\$` |
| `rehypeCitation` | `bibliography: src/content/bibliography.bib`, `csl: apa`, `linkCitations` | Keep unchanged and inert (no `[@key]` is emitted); see 3.4 |
| `remarkFootnotes`, `remarkDirective` (`:::output`), `rehypeCodeCopy`, `rehypeWrap*`, Shiki `github-light/dark` | | Keep |

### 1.7 SEO and meta

`Seo.astro` writes `<title>`, description, canonical, Open Graph, Twitter card and JSON-LD `Article` with
`publisher: Hugging Face`. `index.astro` always passes an OG image `/thumb.auto.jpg?v=<hash>` (file does not exist).
`robots.txt` is `Allow: /` plus a sitemap line. Recommendation: `robots.txt` `Disallow: /`, add
`<meta name="robots" content="noindex,nofollow">`, drop the publisher and OG image. Favicon: keep
`favicon.svg` (real SVG), drop the two PNG icon links (LFS pointers).

### 1.8 Dark mode and TOC

`ThemeToggle` stores `theme` in `localStorage` (first party) and falls back to `prefers-color-scheme`; the head
inline script sets `data-theme`. Embeds re-render on theme change. Keep. TOC is built at runtime from `h2`/`h3`
of `main` by `toc.ts`, shows a reading-time estimate computed in the browser, and becomes a top bar below
1100 px. Keep. The estimate is the visible prose of the article column (code blocks, KaTeX, SVG and embeds
excluded; 11,925 words on 2026-12-11) divided by 230 words per minute, rounded: 52 min. The listing card on
tomabel.ee carries that figure, not words / 200 of `paper.md` (which gave 76 and was wrong); after a paper
change, copy the page's figure into the card's `meta` in the site repo's `src/content/site.ts`.

### 1.9 Layout tokens

`_grid.css`: body 664 px, prose 620 px, 17 px font; margin column from 1280 px. `_variables.css`: accent
`--primary-base: oklch(0.75 0.12 47)`. Keep defaults. Debug grid: `G` in dev or `?grid`. Our own CSS goes in
`web/app/src/styles/web-edition.css`, imported by the generated `article.mdx`, so no template file is edited for styling.

### 1.10 Docker, nginx, HF metadata (after acceptance only)

- `Dockerfile` (node:20-slim): build args `ENABLE_PDF_EXPORT`, `ENABLE_LATEX_EXPORT`, `ENABLE_LATEX_CONVERSION`,
  `ENABLE_NOTION_IMPORT` (all default on/off as documented in the file); `npm ci`, copies `public/data`, builds,
  downloads Chromium, runs PDF/LaTeX export, fetches pandoc from github.com.
  Recommended for the paper: `ENABLE_PDF_EXPORT=false`, `ENABLE_LATEX_EXPORT=false`, `ENABLE_NOTION_IMPORT=false`.
- `nginx.conf`: port 8080, gzip, `/health`, `/_astro/` immutable cache, SPA-style fallback. Keep as is.
- `entrypoint.sh`: Notion import hook, then nginx. Unused.
- README frontmatter for a Space: `title`, `short_desc`, `emoji`, `colorFrom`, `colorTo`, `sdk: docker`, `pinned`,
  `header: mini`, `app_port: 8080`, `tags` (must keep `research-article-template`), `thumbnail`. **`web/README.md`
  must not carry this block before acceptance** (`sync:template` preserves `README.md`).

## 2. Placement: `web/` subdirectory (recommended) vs sibling repo

### 2.1 How `sync:template` behaves (from `app/scripts/sync-template.mjs`)

- `APP_ROOT` = the `app/` folder holding the script; `PROJECT_ROOT` = its parent. It clones
  `https://huggingface.co/spaces/tfrere/research-article-template` into `PROJECT_ROOT/.temp-template-sync`
  and copies the template root over `PROJECT_ROOT`.
- Preserved (never overwritten): `app/src/content`, `app/public/data` (symlink), lockfiles, `node_modules`,
  `README.md`, `tools`, `.git`, `.gitignore`, `app/public/thumb*`.
- Sensitive (skipped unless `--force`): `app/package.json`, `app/astro.config.mjs`, `app/src/components/Seo.astro`,
  `Dockerfile`, `nginx.conf`. But `package.json` dependencies and scripts are still **merged** from the template
  and differing versions overwritten (so a local `playwright` pin is reverted).
- Everything else is overwritten: `app/src/pages/index.astro`, `Footer`, `MetaColumns`, `HfUser`, `_base.css`,
  `embed-runtime.js`, `check-embed.mjs`, `public/robots.txt`, `hf-space-parent-listener.js`, plus root files
  `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `CONTRIBUTING.md`, `LICENSE`, `.gitattributes`, `.dockerignore`,
  `entrypoint.sh`, `.ai/`, `create-research-article/`, `scripts/`, and `app/scripts/sync-template.mjs` itself.

### 2.2 Verdict

**`web/` works unchanged** if it holds the template layout (`web/app/`, `web/Dockerfile`, `web/nginx.conf`, ...):
`PROJECT_ROOT` becomes `web/`, the temp clone lands in `web/.temp-template-sync` (ignored by `web/.gitignore`,
which sync preserves), and the root repo, its `Makefile`, gates and `git archive` artifact (explicit path list,
no `web/`) are unaffected. Our converter lives in `web/tools/`, which sync preserves; generated content lives in
`app/src/content/`, also preserved. A sibling repo buys nothing sync-wise and would split the converter from the
`paper.md`/`params.json` it reads (no same-commit reproducibility). **Recommendation: `web/`.**

### 2.3 What sync breaks, and the handling

| Item | Handling |
|---|---|
| Local patches in overwritten files (section 5) | Keep them as `web/patches/*.patch` and apply with `web/tools/apply_patches.sh` after every sync; `check:web` fails if a forbidden string is back |
| Template pulled from HF (network read) | Do not use `sync:template` directly. `web/tools/sync_local.sh` copies `app/scripts/sync-template.mjs` to a temp name, `sed`-replaces `TEMPLATE_REPO` with the local clone path, and runs `--dry-run` first. Update the local clone first, then record its commit in `web/TEMPLATE_VERSION` (now `5313a10`). Not executed: verify the local clone path works with the LFS filter |
| `playwright` pin reverted by the dependency merge | `apply_patches.sh` re-pins (section 7) |
| Template `.gitattributes` (LFS for png/csv/json/pdf), `AGENTS.md`, `CLAUDE.md`, `CONTRIBUTING.md`, `create-research-article/`, `scripts/release.mjs` reappear | Post-sync script deletes `.gitattributes`, `CONTRIBUTING.md`, `create-research-article/`, `scripts/`; replaces `AGENTS.md` with `web/tools/AGENTS.web.md` ("generated from `../paper.md`, never hand-edit `app/src/content`") |
| `src/pages/dataviz.astro`, `banners.astro` (Plotly/D3 CDN, gallery routes) return | Deleted by the post-sync script |
| LFS pointer PNGs return | Deleted by the post-sync script |

### 2.4 Keeping `web/` off the public remote

Because `origin` is public and `README.md` names the author, `web/` must not be pushed. Concrete guard:

- Work on a local branch `web-edition` that is never pushed; `main` carries nothing from `web/`. The user's usual
  "commit and push when done" habit does **not** apply to this work, and later agents must be told so.
- Optional hook (not installed): `.git/hooks/pre-push` that exits 1 when a pushed ref is `refs/heads/web-edition`
  or when `git diff --name-only <remote-sha>..<local-sha>` touches `web/`.
- Generated content is not committed: `web/.gitignore` lists `app/src/content/article.mdx`, `chapters/`,
  `bibliography.bib`, `assets/data/`, `embeds/` outputs, `app/dist`, `app/.astro`, `node_modules`, `.temp-*`,
  `app/.embed-check`. Committed: `web/tools/`, `web/patches/`, the hand-written embed sources, `web/README.md`.
- Add `web/node_modules`, `web/app/dist`, `web/app/.astro` to `.graphifyignore` and `.code-review-graphignore`.

(This is a reversible technical choice. If a logged pick is wanted, run it through `/decision-picker`.)

## 3. Converter spec: `paper.md` -> MDX

Tool: `web/tools/convert.py`, Python 3 stdlib only (matches `analysis/`), run as `python3 -I`, deterministic
(two runs give byte-identical output). It reads `../paper.md`, `../analysis/figure_cost_shift.py` (import, no
`main()`), and writes only under `web/app/src/content/` and `web/app/public/`. Every generated file starts with
`{/* GENERATED from paper.md by web/tools/convert.py - do not edit */}` (MDX comment; frontmatter files carry it
as a YAML comment). `paper.md` uses a small grammar, so a line-based tokenizer is enough; no CommonMark library.

### 3.1 Block grammar actually present in `paper.md`

H1 (line 1), `---` rules, two bold meta lines (5 `Authors`, 7 `Keywords`), H2/H3, paragraphs, 14 bullets,
8 ordered items, 15 pipe tables (14 followed by a `Table:` caption line; Table 5.1 has a bold lead-in at line 288
instead), 7 text fences (lines 306 to 396), one image with a pandoc attribute (line 252), two italic-only
paragraphs (lines 207, 284). Inline: `*em*`, `**strong**`, backtick code, `[N]` citations, `§`/`Section`/`Table`/
`Appendix` cross-references, raw URLs only inside the reference list (66), one `](` pair in the body. No
footnotes, no HTML, no `<`, no math. Checked hazards for MDX: `$` on 32 lines (currency), `{width=100%}` at line 252,
one bare `>` at line 461 (safe), `&` on 9 lines (safe).

### 3.2 Files and the Part I / Part II grouping

Headings are copied verbatim. The Part labels already live in the H2 text ("3. PART I: ...", "4. PART II: ...",
"5. ... (Part II)", "6. ... (Part II)") and line 207 states Part II = Sections 4 to 6, so the converter adds **no**
synthetic Part headings (they would be invented text). Grouping is kept in the folder layout and the import order
in `article.mdx`.

| Folder / file under `app/src/content/chapters/` | Source (paper.md lines) | Group |
|---|---|---|
| `front/01-introduction.mdx` | §1, 17 to 66 (1.1 to 1.4) | front |
| `front/02-background.mdx` | §2, 70 to 111 (2.1 to 2.5) | front |
| `part-1/03-probabilistic-attestation.mdx` | §3, 113 to 201 (3.1 to 3.5) | Part I |
| `part-2/04-operator-synthesis.mdx` | §4, 205 to 278 (4.1 to 4.4), includes the Part II intro (207) and the figure | Part II |
| `part-2/05-cost-accounting.mdx` | §5, 282 to 477 (5.1 to 5.7) | Part II |
| `part-2/06-attestation-centralization.mdx` | §6, 481 to 528 (6.1 to 6.4) | Part II |
| `closing/07-open-problems.mdx`, `closing/08-conclusion.mdx` | §7 (532 to 556), §8 (560 to 566) | closing |
| `back/99-references.mdx` | References, 570 to 826 | back |
| `back/appendix-a-ethics.mdx` ... `appendix-e-supplementary.mdx` | Appendix A to E, 830 to 872 | back |

Not chapters: lines 1 to 15 become frontmatter (title = line 1, `authors` from line 5, `tags` from line 7,
`description` = the abstract at line 13). Appendices A to D (ethics, open science, AI-use disclosure, legal) stay
visible: no Accordion, because the venue requires the disclosure to be readable.

`_article.mdx` (built name, see section 10) body = `import` lines in the order above, one `<Chapter />` each, plus
`import '../styles/web-edition.css'` (relative to `src/content/`).

### 3.3 Element mapping

| paper.md | MDX |
|---|---|
| `## N. Title`, `### N.M Title` | markdown headings, text verbatim; `rehype-slug` gives ids. Cross-reference targets are computed with `github-slugger` (same library); the post-build gate checks every `#id` resolves |
| paragraph, `*em*`, `**strong**`, `` `code` `` | unchanged; every `$` -> `\$` outside code |
| bullets / ordered lists | unchanged |
| `---` | dropped (section boundaries are headings) |
| ```` ```text ```` fences (§5 formulas) | unchanged (Shiki, copy button) |
| pipe table + `Table: caption` | `<figure className="paper-table" id="tbl-5-2">` + the table (blank lines around it) + `<figcaption>` with the caption (backticks -> `<code>`, `[N]` -> links). Id from the caption's "Table N.M"; captions without a number get `tbl-<section>-<k>`. Table 5.1's bold lead-in is kept as its caption |
| table with >= 6 columns or any cell > 100 chars | wrapped in `<Wide>` (see 3.5) |
| image at 252, `{width=100%}` | removed from markdown; replaced by `<HtmlEmbed src="d3-cost-shift.html" wide ...>` (section 4); the attribute is not copied |
| `**Authors:**`, `**Keywords:**` | frontmatter |
| `§N.M`, `Section N.M`, `Sections N, M`, `Table N.M`, `Tables 5.4–5.7`, `Appendix X` | link each number token to its target when the target exists; text is unchanged (79 + 24 + 24 + 9 occurrences) |

### 3.4 References and citations

**What the template uses.** `rehype-citation` 2.3.1: `[@key]`, `[@a; @b]`, narrative `@key`, resolved against
`app/src/content/bibliography.bib`, CSL `apa` (author-year) by default, built-ins `apa`, `vancouver`, `harvard1`,
`chicago`, `mla` or a CSL file. Read from `dist/node/src/generator.js` and `gen-citation.js` (the Context7 docs
service was unavailable; this is from the package source):

- The plugin runs per MDX file. `citationId`, the citeproc registry and the bibliography are created inside the
  per-file transformer, and each chapter is its own module, so numeric numbering restarts in every chapter and
  each chapter that cites anything appends its own bibliography (the footer script then moves all of them,
  without deduplicating).
- Numeric `linkCitations` replaces each digit run in the rendered text with a link to `#bib-<key lowercased>`
  assuming digit run i = entry i; collapsed ranges like "1–3" break that assumption.
- The paper's numbers are not first-appearance order (47 positions differ; refs 82 to 86 first appear at line
  872, after ref 128).

**Decision: do not use `[@key]` for the visible citations.** The converter emits the paper's own numbers as
explicit links and renders the reference list itself; `rehype-citation` stays configured but inert.

Citation forms found (outside the reference list): `[N]` 183, `[N, M]` 43, `[N, M, K]` 10,
`[N, M, K, L]` 3, `[N–M]` 3, `[N, M–K]` 3, `[N, M, K, L–P]` 1, spread over 65 paragraphs, 11 list items, 39 table rows.

| Source | Output |
|---|---|
| `[12]` | `\[[12](#bib-r012)\]` |
| `[1, 2]` | `\[[1](#bib-r001), [2](#bib-r002)\]` |
| `[68–72]` | `\[[68](#bib-r068)–[72](#bib-r072)\]` (both endpoints linked, range text untouched, no expansion) |
| `[26, 27, 49, 60–63]` | each number or endpoint linked, separators untouched |
| inside a table cell or a caption string | same markup; in a `figcaption` as `<a href="#bib-r012">` |

Gate: removing the link markup reproduces the source text byte for byte, and the multiset of cited numbers per
chapter equals the multiset in `paper.md`.

**Key scheme: `r<NNN>`** (`r001` ... `r128`, the number inside `**[N]**`, zero-padded). It is the identity the paper
already uses; anchors are `bib-r087`, the same `#bib-` prefix the template's CSS targets
(`_layout.css`: `a[href^="#bib-"]` never breaks; `_footer.css`: `li:target`). Keys change when the paper
renumbers, which is also true of the paper's own `[N]`. Content-derived keys (author + year + word) were
rejected: they need parsing of free-text entries, and the 128 entries do not share a grammar (organizations,
regulations, grey literature, 4 entries without a quoted title).

**Reference chapter.** `back/99-references.mdx` renders exactly what `post-citation.mjs` would, as raw markup:

```
<div id="refs" class="references csl-bib-body"><ol class="references">
<li id="bib-r001">Apple Inc. “...” <em>WWDC22 Session</em>, ... <a href="https://developer.apple.com/...">https://...</a>.</li>
...
</ol></div>
```

The footer script already finds `#refs`, moves it under its own "References" heading, and the footer CSS styles
`ol`/`li`/`:target`. Entries 1 to 128 are contiguous in `paper.md`, so native `<ol>` numbering equals the paper's.
Inline conversion is limited to `*em*` -> `<em>`, bare `https://...` -> `<a>` (trailing `.`/`)` kept outside the
link), `\'` -> `'`; everything else is verbatim, including "[grey literature]" and "Archived:" URLs.
Gate: for each i, text(li_i) == paper.md reference i without the `**[i]**` prefix; 128 items; no entry lost.

**`bibliography.bib`.** Generated as a machine-readable export and to keep the template contract
(`astro.config.mjs` names the file): one `@misc{r001, note = {<verbatim text>}, url = {...}, doi = {...}}` per
reference, where `url`/`doi` are literal regex extractions of `https?://...` and `10.\d+/...` from that entry
and nothing else is parsed (no author/title/year fields, so none can be wrong). Braces are escaped. Gate: the
file parses and holds 128 keys equal to the `refs` list. Optional later: a `references.json`.

### 3.5 Where Note, Sidenote, Glossary, Wide, Accordion earn their place

Rule for all five: wrapped text is a verbatim paragraph or sentence of `paper.md`, selected by a text-prefix
anchor in `web/tools/components.json` (not a line number); a missing anchor fails the conversion. The only authored text on the web is the accordion title and the two table_embeds titles and descriptions.

**Note** (caveats the paper itself sets apart from its argument):
- line 284, "Our equations are accounting identities (quantity × price), not predictive models..." -> `Note variant="neutral"`, no `title` (the source has none).
- line 286, "Terminology. "LLM tokens" ... "Clearance tokens" ..." -> `Note variant="neutral"`.
- line 477, "**Limits.** The flows are synthetic forms on localhost..." -> `Note variant="info" title="Limits"` (title = the paper's own bold lead-in).
- line 117, "The original search is not PRISMA-replicable..." -> `Note variant="info"`.
Not `danger`: nothing in the paper is a warning.

**Sidenote** (provenance, margin only >= 1280 px, inline below): quote Appendix B's sentence that
`analysis/cost_model.py` "regenerates every §5 number and asserts that each appears verbatim in the paper" after
Table 5.2 and Table 5.3; quote the line-477 sentence "its `--check-paper` mode checks every row of Tables 5.4–5.7
against the logs" after Table 5.4. Both exist in the paper; the Sidenote only moves them next to the numbers.
The line-477 Note keeps its paragraph whole, so the Table 5.4 Sidenote repeats one sentence; drop that Sidenote if
the duplication is unwanted.

**Glossary** (tooltip, first occurrence per chapter). Only terms the paper defines; definition = the paper's
defining clause, extracted at conversion time:
`APB` (line 37 clause after "Advanced Persistent Bot (APB):"), `Environmental Forgery` and `Operator Synthesis`
(line 45), `OpSyn`/`EF` (caption line 197: "EF = Environmental Forgery; OpSyn = Operator Synthesis"),
`input synthesis` (line 66), `PPI` (line 256, "pay-per-install (PPI)"), `GL` (line 163, "grey-literature (GL)"),
`Attester`/`Issuer`/`Origin` (line 497). **Not glossed**: PAT, DBSC, CDP, VOPRF, RE, MoLE, because the paper never
expands them in running text (PAT is expanded two ways: "Apple Private Access Tokens", line 21, and
"Platform Anonymous Attestation (PATs)", line 50; DBSC only inside reference titles). Importing a definition from
outside `paper.md` would add content. Flag for the manuscript owner, not for the converter.

**Wide**: tables with >= 6 columns or cells > 100 characters (664 px body column): Table 3.2 matrix (line 133),
Table 4.2 tiers (244, cells up to 273 chars), Table 5.2 (324, 7 columns), 5.4 (419, 7), 5.5 (431, 6); also
Tables 2.5 (100) and 4.1 (213) if the check shows overflow. The cost-shift embed uses `wide`.

**Accordion**: exactly one: the §3.1 "**Query.**" paragraph (line 121), a literal Boolean search string,
`Accordion title="Search query"`. Nothing else is long and skippable: the appendices, limits and tables carry the
argument or the disclosure.

### 3.6 Conversion gates (new, live in `web/tools/check_web.py`; none touches the existing gate list)

1. Text fidelity per chapter (paragraph level, after removing allowed wrappers/links/escapes).
2. Citation and reference gates of 3.4.
3. Table fidelity: every cell text equals `paper.md`'s.
4. No invented numbers: every numeric token in generated MDX and embed JSON appears in `paper.md`,
   `analysis/params.json` or `measurement/results/summary.json`.
5. Determinism: two runs, identical bytes.
6. Root gates unchanged: `git status --porcelain -- . ':!web'` identical before and after, and the cheap gates
   (`check_refs.py`, `check_spelling.py`, `make numbers`, `analyze.py --check-paper`) still print the lines in
   `.web-baseline/gates-before.txt`.
7. Built output: internal `#id` links resolve; no third-party requests (section 5).

## 4. Embeds

### 4.1 `d3-cost-shift.html` (required)

- **Data.** Not `params.json`. The converter imports `analysis/figure_cost_shift.py` (module top level only; its
  `main()` is guarded; matplotlib 3.11.2 is installed) and writes `assets/data/cost_shift.json` =
  `{types, attackers, costs, colors, grid, source, inputs, note}` with `grid` resolved from the `F,P,K,A,D = range(5)` constants.
  One source of truth with the PDF figure; the embed contains no hand-copied cell. Do not edit the script.
- **Mount.** `Embed.mount('d3-cost-shift', async ctx => {...})`, `data="cost_shift.json"`, `wide`, 5x5 grid of
  labeled cells (the text labels already carry meaning, so color is never the only channel).
- **Interaction (honest value).** The static figure already shows everything. The web gains: click or focus a
  legend item to highlight every cell of that cost category (rows IV and V are Device / account in all five
  columns); row and column hover/focus shows the type and attacker names; keyboard operable; dark mode.
  Keep the default state equal to the PDF.
- **Colors.** `ctx.colors('categorical', 5)` mapped to the 5 cost categories in `costs` order; text color per
  cell from luminance (`d3.hsl(c).l > 0.6`). The PDF's hex `COLORS` are not reused.
- **Text.** `title` = first clause of the paper caption ("Where the attacker's marginal cost lands, by defense
  type (rows) and attacker class (columns)."); `desc` = the rest of the caption, verbatim, including
  "authors' assessment, not a measurement" and "Generated by `analysis/figure_cost_shift.py`".
  `ctx.describe()` names rows and categories, no counts.
- **Fallback.** `<noscript><img src="/assets/figures/cost_shift.svg" alt="..."></noscript>` next to the embed in the chapter MDX
  (built that way, section 10), with the SVG copied from `figures/cost_shift.svg` by the converter (print and no-JS).
- Check: `npm run check:embed -- d3-cost-shift.html --data cost_shift.json --widths 360,760,1100`.

### 4.2 Optional embeds (params.json / results lineage)

No slider or calculator: a live formula would print numbers no gate produces. These two re-draw numbers that are
already printed in the paper tables. The chain is `params.json` -> `cost_model.py` -> `make numbers`
(verbatim check against paper.md §5) -> table in `paper.md` -> converter JSON -> embed. Values are parsed from the
table cells, never recomputed.

| Embed | From | Draw |
|---|---|---|
| `d3-tier1-token-cost.html` | Table 5.3 (402 to 407) | log-log lines, cost per clearance token vs rate limit R, three scenarios; one dashed reference at "one cent" (text of line 411) |
| `d3-pass-intervals.html` | Table 5.6 (450 to 457) | forest plot, pass counts with the printed Wilson intervals; tooltips show only the table's strings |

### 4.3 Verdict per table (is an interactive view genuinely better?)

| Table | Verdict | Reason |
|---|---|---|
| 1.3 axis quadrants (47) | no | 2x2 text |
| 2.5 survey comparison (100) | no | prose comparison, 6 rows |
| 3.2 mechanism matrix (133) | no | every cell carries a citation; a lookup table |
| 3.4 evidence grading (171) and cost-type shift (189) | no | long text cells |
| 4.1 assumptions (213), 4.2 tiers (244) | no | text; Wide only |
| 5.1 parameters (290) | no | static list; status column already says verified/assumption |
| 5.2 hybrid sensitivity (324) | maybe (P3) | the text claim "f moves cost per success more than P" is visual, but values span only 0.01 to 0.60; keep the table, add only if time allows |
| 5.3 Tier 1 cost vs R (402) | yes | values span four orders of magnitude and scale as 1/R; a log axis shows what a table cannot |
| 5.4 detection signals (419), 5.5 VLM cost (431) | no | counts like 10/10; the table is the clearest form |
| 5.6 passes with Wilson CIs (450) | yes | the claim is non-overlapping intervals (VLM 82 to 97 % vs scripted 13 to 47 %); intervals read at a glance. Gain is the static picture; hover is incidental |
| 5.7 kinematic flags (463) | no (P3) | two percentage columns; a paired dot plot is possible but not needed |
| 6.1 goals per scheme (505) | no | Yes/Partial/No with cell qualifiers; coloring would flatten them |

The figure at line 252 is the required one; 5.3 and 5.6 are the recommended extras.

### 4.4 As built (phase 3a)

Files: `embeds/d3-cost-shift.html`, `embeds/d3-tier1-token-cost.html`, `embeds/d3-pass-intervals.html`; data `cost_shift.json`,
`tier1_token_cost.json`, `pass_intervals.json` (all written by `tools/export_embed_data.py`, which `paper_to_mdx.py` calls through `write_all()`);
the table embeds are placed by the `table_embeds` list of `tools/components.json`, right after the table and its sidenotes (the table itself stays).
All three mount through `Embed.mount` with the vendored D3, theme through CSS variables, `ctx.colors()`, `ctx.describe()`, a per-embed
source footnote read from the data file, and no request outside `127.0.0.1`.

| Embed | Built | Source of each value | Interaction (only reveals data already in the file) |
|---|---|---|---|
| `d3-cost-shift` | yes (required) | `analysis/figure_cost_shift.py` constants, imported; `source` map in the JSON | Legend buttons highlight one cost category (toggle); hover/focus names row, column, category; arrow keys move between cells. Below 560 px the grid becomes five labeled lists (every cell fully labeled, so only the legend is interactive). Default state equals the PDF |
| `d3-tier1-token-cost` | yes | printed rows of Table 5.3 in `paper.md` (line per point in `source`) | Hover or arrow keys read one rate limit: tooltip prints the table's own strings. Dashed one-cent line, source says it is the text's phrase, not a cell |
| `d3-pass-intervals` | yes | printed rows of Table 5.6 in `paper.md` (line per row in `source`) | Hover or up/down keys read one agent: tooltip prints every printed cell of the row |

Why the paper.md rows are the canonical source (checked, not assumed): `make numbers` runs `analysis/cost_model.py`, which asserts that its Table 5.3
(from `params.json`) appears verbatim in `paper.md` section 5, and `measurement/analyze.py --check-paper`, which regenerates every Table 5.6 row
from `measurement/results/summary.json` and the raw logs and asserts it appears verbatim. Parsing the printed rows therefore inherits both gates and
recomputes nothing. The exporter fails when a table moves, a cell does not parse, or a printed interval does not contain passes/runs (a consistency
assertion only; the ratio is a dot position and is never printed).

Per-table justification:

- **Table 5.3: built.** 12 values spanning four orders of magnitude, tied to the rate limit by division; on two log axes the three scenarios are three
  parallel descents and the position of each against the one-cent line is readable at once, which a column of `$0.0004` to `$15.60` cannot show.
  The embed supplements the table (which stays, with exact values). Reading it also exposes something the table hides in plain sight: at R = 100 only the
  low owned-device line is under one cent (the high line is $0.025), and the rented Mac line stays above one cent even at R = 1000 ($0.016), while the text
  after the table says "At `R` ≥ 100 it drops below one cent" for the farmed token generally. The embed prints only table values, so it does not contradict the table;
  the sentence in `paper.md` should be checked by the authors (not changed here).
- **Table 5.6: built.** The claim is about interval overlap (VLM 82 to 97 % against scripted 13 to 47 %), and intervals are read by position, not
  as strings; the plot also makes the kimi-k3 row's width (6 runs, 61 to 100 %) visible. Dot position is passes/runs; the bar is the printed whole-percent Wilson
  interval. Circle versus diamond (not only color) separates scripted rows from LLM or VLM agent rows; that grouping is read from the printed agent name
  (`family` in the JSON, documented in its `fields`), nothing measured.
- **Table 5.2 (hybrid sensitivity): not built.** Values span only 0.01 to 0.60 and the table is a two-way grid of 20 cells that a reader scans fine; a chart adds a second encoding without a new reading.
- **Table 5.7: not built.** Two percentage columns; no claim that a plot proves faster than the rows.

Deviations: the table embeds are not `wide`; an embed's automatic "Figure N" prefix (section 1.3) numbers them Figure 2 and Figure 3 on the web, with no counterpart in the PDF
(their `desc` opens with "Plots the values of Table 5.x above"). `components.json` titles and descs for these two are new short strings (labels, no data); the only authored text
is those, plus the accordion title; wrapped passages stay verbatim. `d3-cost-shift` titles come from the paper caption as before.

## 5. Telemetry, anonymity and HF audit

Everything below is in files that `sync:template` overwrites, except where marked "protected". Implement as
`web/patches/*.patch` plus `apply_patches.sh`, then verify with `check:web` (grep of source and `dist/`, and a
Playwright request log asserting zero non-localhost requests).

| # | Where | What it does | Action |
|---|---|---|---|
| 1 | `app/src/styles/_base.css` line 1 | `@import` Google Fonts: every page view contacts Google (IP, UA, Referer) | Remove; the font stack falls back to `system-ui`. To keep the face, self-host (a `@fontsource` package, name to verify) |
| 2 | `app/src/pages/index.astro` lines 270 to 273 | blocking `<script>` for D3 and medium-zoom from `cdn.jsdelivr.net` | Replace D3 with `/vendor/d3.min.js`; drop medium-zoom (only used by `Image`, which we do not use) |
| 3 | `app/public/scripts/embed-runtime.js` line 25 | `D3_URL` jsDelivr; runtime injects a `<script>` | Set to `/vendor/d3.min.js` |
| 4 | `app/scripts/check-embed.mjs` line 35 | same D3 URL for the checker | Point at the vendored file (verify how the harness server maps `/scripts/`) |
| 5 | `app/src/pages/dataviz.astro`, `banners.astro` | routes `/dataviz`, `/banners`; Plotly from `cdn.plot.ly`, D3 and medium-zoom from jsDelivr | Delete both pages |
| 6 | `app/src/components/Footer.astro` lines 54 to 60 | "Made with ... research article template" linking to the HF Space | Replace with plain text "Built with the research-article template (CC BY 4.0), Astro and D3." (keeps attribution, no HF URL) |
| 7 | `app/src/components/Seo.astro` (protected from sync) | JSON-LD `publisher: Hugging Face`, `author` names, `og:image` | Remove `publisher`; no image |
| 8 | `app/src/pages/index.astro` lines 19 to 37, 145 to 150, 221 to 223 | OG image `/thumb.auto.jpg?v=` (missing), PNG icon links to LFS pointers, `.hf.space` iframe-refresh script (lines 322 to 367) | Drop OG image, PNG icon links and the iframe script |
| 9 | `app/src/components/MetaColumns.astro` line 216 | "PDF (Pro)" link to `huggingface.co/subscribe/pro` | Moot with `showPdf: false`; delete the block anyway |
| 10 | `app/src/scripts/layout/meta.ts` lines 94 to 109 | `wirePdfAccess`: `window.parent.postMessage({type:'USER_PLAN_REQUEST'}, '*')` | Only runs when `pdfProOnly` is true; keep it false |
| 11 | `app/public/hf-space-parent-listener.js` | parent-window `message` listener for HF | Delete |
| 12 | `app/src/components/HfUser.astro` | fetches `huggingface.co/api/users/<name>/avatar` | Delete (demo only) |
| 13 | `app/public/robots.txt` | `Allow: /`, sitemap, llms.txt | `Disallow: /`; add `<meta name="robots" content="noindex,nofollow">` |
| 14 | `astro.config.mjs` (protected) | `SPACE_ID` -> `site` = `*.hf.space`; sitemap; `llms.txt` plugin (writes the article plus DOI/authors) | Remove sitemap and llms.txt; never set `SPACE_ID` |
| 15 | `app/package.json` (protected) | `author` "Thibaud Frere", `homepage`, `repository`, `bugs` pointing to HF | Set `name`, `private: true`; drop author/homepage/repository/bugs (the sync merge only touches dependencies and scripts) |
| 16 | Footer/Cite block built from `authors` | BibTeX `author={Anonymous submission}`, key `submission_...`; no year because `published` is absent | Acceptable as is. Optional patch: hide the Cite popover and footer citation block |
| 17 | `README.md` frontmatter, `og:sync`, `create-research-article` CLI, `Dockerfile` | HF Space metadata, `*.hf.space` thumbnail URL, CLI that runs `huggingface-cli repo create` and `git push space main` | `web/README.md` plain; never run `og:sync` or the CLI; Dockerfile unbuilt until acceptance |
| 18 | **Astro CLI telemetry** | anonymous usage events on `dev`/`build` by default (verified in phase 2: `@astrojs/telemetry` honors `ASTRO_TELEMETRY_DISABLED` and `TELEMETRY_DISABLED`; it does not read `DO_NOT_TRACK`, which is exported anyway) | Export `ASTRO_TELEMETRY_DISABLED=1` and `DO_NOT_TRACK=1`, run `npx astro telemetry disable`, confirm with `npx astro telemetry status`; put the exports in every `web/tools` script and in `web/README.md` |
| 19 | npm / Playwright | `npm ci` contacts the npm registry (necessary); a Chromium download would contact cdn.playwright.dev | `npm ci --no-audit --no-fund`; use installed browsers (section 7) |
| 20 | `localStorage.theme` | first-party preference | Keep |
| 21 | Demo content under `src/content` (chapters, embeds, data, images) | `tfrere`, Hugging Face, Thibaud Frere in `article.mdx`, `HfUser` use in `greetings.mdx` | Remove all of it at scaffold time; `src/content` is sync-preserved, so it stays removed |

Also fixed by design: no `authors` other than "Anonymous submission", no `links`, no `doi`, no `licence`,
no `published`, `showPdf: false`. A repo-level caution (not a web-edition item): `README.md` lines 3 and 5
and the public remote already name the author; fix that before anything from `web/` is ever shared.

Verification, all on the built `dist/` and the source tree: no match for
`huggingface|hf\.space|hf\.co|tfrere|Thibaud|Frere|jsdelivr|googleapis|gstatic|plot\.ly|unpkg|cdnjs` plus the author's handle and surname (taken from `README.md` lines 3 and 5 and the local git user at check time; not written in this file);
loaded resources (`script src`, `link href`, `@import`, `img src`, `fetch`) all same-origin; Playwright
`page.on('request')` shows only `127.0.0.1`. Plain `<a href="https://doi.org/...">` links in the reference list
are outbound hyperlinks, not loads, and are allowed.

## 6. Gates for the web edition

Section 3.6 lists the converter gates. Add `check_web.py` and the `check:web` npm script under `web/`. Do not
add them to the root `Makefile` or to `README.md`'s Build list while the edition is unreleased (that list is the
single authoritative record and its own rule is not to copy it). Whether to record a web gate there after
acceptance is the owner's call.

## 7. Commands (not run)

Environment found: `node v24.22.3`, `npm 12.2.3`, `pnpm` and `yarn` present, `pandoc`, `lychee`, `Xvfb`,
`matplotlib 3.11.2`, system `chromium 158`. Template needs `node >= 20` (Dockerfile uses 20). Template lockfile
pins Astro 4.16.19, `playwright 1.55.0`, `sharp 0.33.5`, `rehype-citation 2.3.1`. Node 24 with this stack is
unverified; if `npm ci` or the build fails, use Node 20 (`npx -p node@20 npm ci`).

**Playwright browsers.** Installed in `~/.cache/ms-playwright`: chromium and headless-shell 1243, 1248, 1255,
firefox 1543/1572, webkit 2359. Required: the lockfile's 1.55.0 wants an older revision (not installed); the
template's `^1.55.0` would resolve to 1.66.0 which wants 1259 (not installed); the global CLI 1.60.0 wants 1223
(not installed). Playwright 1.64.0 wants chromium 1248 (installed). So pin `playwright` and `playwright-core` to
`1.64.0` (exact) in `web/app/package.json` and re-pin after each sync. Verify with
`npx playwright install --dry-run chromium` (must show `chromium-1248`, nothing to download).

```sh
export ASTRO_TELEMETRY_DISABLED=1 DO_NOT_TRACK=1 PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1
cd /home/notroot/Documents/google-botguard-security-research/web/app
npm ci --no-audit --no-fund                      # then pin playwright 1.64.0, update lock
npx astro telemetry disable && npx astro telemetry status
python3 -I ../tools/convert.py                   # paper.md -> app/src/content (generated)
npm run dev -- --host 127.0.0.1                  # localhost:4321
npm run build                                    # prebuild writes article-anatomy.json, then astro build
npx astro preview --host 127.0.0.1 --port 8080   # review the built site
npm run check:embed -- d3-cost-shift.html --data cost_shift.json --widths 360,760,1100
npm run check:embed -- --all
python3 -I ../tools/check_web.py                 # section 3.6 and 5 gates
# from the repo root, after any web work, confirm the paper side is untouched:
git status --porcelain -- . ':!web'
```

Do not run: `og:sync`, `release:*`, `npx create-research-article`, `git push` of the `web-edition` branch.
`export:pdf` and `export:latex` were run once in phase 2 as a test (section 10.5); their output is gitignored.

## 8. After-acceptance checklist (HF Space; none of this is done)

Gate: only after notification (IEEE S&P 2027 cycle 2 notification is 5 Mar 2027, camera-ready 8 Apr 2027,
`docs/venue.md`), the camera-ready de-anonymization, and the owner's explicit go-ahead.

1. Decide placement of the public copy (merge `web-edition` into `main`, or a fresh public repo); un-anonymize
   `authors`, add `affiliations`, `published`, `doi`, `licence` (paper.md and the template's CC BY 4.0 attribution),
   `links` (paper PDF, artifact). Restore the template's `LICENSE` file and the author credit that phase 2 removed from
   `web/` (the template `LICENSE` names its author, which the anonymity strip list forbids under `web/`; CC BY 4.0
   requires the notice to ship with any public redistribution).
2. Restore the template credit link in `Footer` if wanted, and re-enable `showPdf` only if a web-typeset PDF is
   desired (`export:pdf`); otherwise link to the IEEE PDF.
3. Write the Space `README.md` frontmatter: `title`, `short_desc`, `emoji`, `colorFrom`, `colorTo`,
   `sdk: docker`, `pinned`, `header: mini`, `app_port: 8080`, `tags` including **`research-article-template`**
   (never remove it; it feeds the gallery), `thumbnail`.
4. Create a real thumbnail (`app/public/thumb.auto.jpg`); `npm run og:sync` rewrites the README `thumbnail` with
   the content hash.
5. Docker build args: `--build-arg ENABLE_PDF_EXPORT=false --build-arg ENABLE_LATEX_EXPORT=false
   --build-arg ENABLE_NOTION_IMPORT=false`; Docker must run `python3 tools/convert.py` before `npm run build` or
   the generated `src/content` must be committed for the Space (the Dockerfile copies only `app/`).
6. Create the Docker Space (`huggingface-cli repo create <user>/<space> --repo-type space --space_sdk docker`),
   `git remote add space git@hf.co:spaces/<user>/<space>`, `git push space main`; watch the Factory tab, status
   "Running"; stale cache -> empty commit and push.
7. Decide analytics: none by default; the template ships none.
8. Re-run the web gates with `HF`-free patches reverted deliberately (the anonymity grep list changes), then
   `sync:template:dry` to pick up template updates.

## 9. Open items and blockers for later phases (phase 1 text; phase 2 results are in section 10)

- **Blocker for any publication, not for phases 2 and 3:** the public remote and `README.md` identify the author.
  `web/` stays local (section 2.4).
- The `cost_shift` premise ("driven by params.json") was wrong; the plan uses the figure script's constants and
  offers params-lineage charts for Tables 5.3 and 5.6 instead. Tell the owner if a params-driven §5 chart was
  wanted.
- Playwright must be pinned to 1.64.0 or Chromium 1259 downloaded.
- Context7 returned "Invalid API key"; template library facts are from source, not current docs. Verify:
  Astro telemetry env vars, sitemap behavior without `site`, `check-embed` harness path for the vendored D3,
  Node 24 with this lockfile, local-clone `sync:template` run with the LFS filter.
- Manuscript observations (not changed here): PAT and DBSC are never expanded in running text; PAT has two
  expansions (lines 21, 50); `[N]` numbering is not first-appearance order (refs 82 to 86, line 872).
- Nothing was committed; the only file written is this one (a throwaway npm spike lives in `/tmp/p1`).

## 10. Phase 2 as built (scaffold, converter, build)

Branch `web-edition` (local, never pushed). Phase 1 text above is kept; where phase 2 contradicts it, this section wins.

### 10.1 Layout and what is committed

```
web/
  app/                       template app (Astro 4.16.19, MDX); package.json + package-lock.json committed
    src/content/_article.mdx        GENERATED, gitignored
    src/content/chapters/**         GENERATED, gitignored (14 chapter files)
    src/content/bibliography.bib    GENERATED, gitignored
    src/content/assets/data/cost_shift.json   GENERATED, gitignored (served at /data/)
    src/content/embeds/d3-cost-shift.html     hand-written, committed (finished embed, see 4.4);
    src/content/embeds/d3-tier1-token-cost.html, d3-pass-intervals.html   hand-written, committed (4.4);
    src/content/assets/data/tier1_token_cost.json, pass_intervals.json    GENERATED, gitignored
    src/styles/web-edition.css      hand-written, committed
    public/assets/figures/          GENERATED copy of figures/cost_shift.svg, gitignored
    public/vendor/d3.min.js         copied from node_modules by tools/vendor_d3.mjs, gitignored
  tools/  paper_to_mdx.py  components.json  export_embed_data.py  vendor_d3.mjs
          post_sync.sh  apply_patches.sh  make_patches.sh  sync_local.sh  AGENTS.web.md
  patches/  13 unified diffs of template-owned files + package_json.mjs
  TEMPLATE_VERSION (5313a10)  README.md  AGENTS.md  Dockerfile  nginx.conf  entrypoint.sh  .dockerignore  .gitignore
```

Generated MDX is gitignored (section 2.4 stands): `make web` regenerates it byte-identically from `paper.md`.
Committed: `web/` sources above, `Makefile`, this file. The root `.gitignore` is untouched; ignores live in `web/.gitignore`.

### 10.2 Commands

```sh
make web        # python3 -I web/tools/paper_to_mdx.py ; npm ci --ignore-scripts when the lockfile is newer ; npm run build
make web-dev    # same preparation, then astro dev on 127.0.0.1:4321
make web-check  # python3 web/tools/check_parity.py against the existing generated content (no regeneration; fails if absent: run make web first)
python3 -I web/tools/paper_to_mdx.py      # converter alone (also what `npm run convert` runs from web/app)
```

Every npm call in the Makefile runs under `env ASTRO_TELEMETRY_DISABLED=1 DO_NOT_TRACK=1 PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1
NODE_OPTIONS=--disable-warning=DEP0040 BROWSERSLIST_IGNORE_OLD_DATA=1`. The two last variables only silence a Node 24
`punycode` deprecation notice from a dependency and a caniuse staleness notice. `make` with no target is unchanged
(`paper.pdf` stays the first target; the new targets are appended).

Verified against source and by running:

- Node 24.22.3 and npm 12.2.3 build the template lockfile family without change (after re-locking for the dropped dependencies).
- `playwright` and `playwright-core` are pinned to `1.64.0` (`web/patches/package_json.mjs`); `npx playwright install --dry-run
  chromium` names `chromium v1248`, and `~/.cache/ms-playwright/chromium-1248` and `chromium_headless_shell-1248` exist, so
  nothing is downloaded. `check:embed` and `export:pdf` ran on it.
- `@astrojs/telemetry` honors `ASTRO_TELEMETRY_DISABLED` (and `TELEMETRY_DISABLED`), not `DO_NOT_TRACK`; `astro telemetry disable` was also run.
- `check-embed.mjs` serves only `/data/` and `/scripts/`; patch 04 adds `/vendor/` so the vendored D3 loads. The placeholder embed passes
  `npm run check:embed -- d3-cost-shift.html --data cost_shift.json --widths 360,760,1100`.
- `rehype-citation` with the generated `bibliography.bib` and zero `[@key]` citations stays inert: no bibliography is appended.
- The reference list is raw JSX, so `post-citation.mjs` (which only sees HTML elements) does not touch it; the footer script
  moves `#refs` into the footer at load (128 `li#bib-rNNN` there in a headless run) and drops the in-container `<h2>References</h2>`.
  The References heading therefore appears in the footer, not in the table of contents, and the list follows Appendix E on the page.
- `sync_local.sh` against the local clone works with the LFS pointers (a `git clone` of the clone). The dry run lists exactly the predicted
  reversions (removed dependencies re-added, playwright back to `^1.55.0`, removed scripts re-added); `--apply` on a copy of `web/`, followed
  by `post_sync.sh` and `apply_patches.sh`, reproduced the tree byte for byte (generated `bibliography.bib` aside).

### 10.3 Converter results

`paper_to_mdx.py` reads `paper.md` and `components.json` (JSON, not the YAML of section 3.5: the standard library cannot parse YAML),
writes only under `web/app/src/content/` and `web/app/public/`, and is idempotent (second run: 0 files changed; the tree hash is identical).

| Chapter file | H2 | H3 |
|---|---|---|
| front/01-introduction | 1 | 4 |
| front/02-background | 1 | 5 |
| part-1/03-probabilistic-attestation | 1 | 5 |
| part-2/04-operator-synthesis | 1 | 4 |
| part-2/05-cost-accounting | 1 | 7 |
| part-2/06-attestation-centralization | 1 | 4 |
| closing/07-open-problems | 1 | 4 |
| closing/08-conclusion | 1 | 0 |
| back/99-references (heading inside `#refs`) | 1 | 0 |
| back/appendix-a-ethics, -b-open-science, -c-ai-tools, -d-legal | 4 | 0 |
| back/appendix-e-supplementary | 1 | 3 |

Citations: 246 bracket groups (183 + 43 + 10 + 3 + 3 + 3 + 1, as counted in 3.4), 331 cited numbers, 124 distinct, all within 1..128;
331 `#bib-rNNN` links in the built page; 128 references and 128 `bibliography.bib` keys `r001`..`r128`. Cross-references: 137 number tokens linked,
0 unresolved; a built-page check found 517 internal `#id` links and 0 unresolved ids. Part I / Part II headings are verbatim H2 text.

Components as built: 4 Note (line 117 and 477 `info`, 284 and 286 `neutral`), 3 Sidenote (after Tables 5.2, 5.3, 5.4), 1 Accordion (the Query paragraph),
7 Wide tables (2.5, 3.2, 4.1, 4.2, 5.2, 5.4, 5.5 by the rule 3.5 gives), 7 of the 11 Glossary entries applied (first occurrence per chapter: APB in 4 chapters, Environmental Forgery in 4,
Operator Synthesis in 8, OpSyn, input synthesis, GL and Attester in 1 each; EF, PPI, Issuer and Origin have no occurrence outside their defining
paragraph or table caption). The figure slot is `<HtmlEmbed src="d3-cost-shift.html" wide data="cost_shift.json" ...>` plus a `<noscript>` image of the static SVG.
`app/src/content/embeds/d3-cost-shift.html` is the finished embed (section 4.4). `export_embed_data.py` imports the constants from `analysis/figure_cost_shift.py` and fingerprints
`analysis/params.json` in `inputs`; no value comes from `params.json` (section 0, item 1).

### 10.4 Anonymity and third-party audit result

Built `dist/` and the source tree match none of `huggingface|hf\.space|hf\.co|tfrere|Thibaud|Frere|jsdelivr|googleapis|gstatic|plot\.ly|unpkg|cdnjs`, nor the author's handle or surname
(case-sensitive grep over `web/` minus `node_modules`) with one exception: `web/patches/*.patch` quote, in their removed (`-`) lines, the template text they delete
(template handle, HF and CDN URLs). A source-tree gate must skip `web/patches/`; the author's handle and surname appear nowhere under `web/` outside `web/patches/`. A headless Chromium load of the preview made 7 requests, all to `127.0.0.1`, with no console
errors. The page carries `<meta name="robots" content="noindex,nofollow">`, no canonical or `og:url` (there is no `site`), no OG image, no JSON-LD publisher,
`robots.txt` is `Disallow: /`. Fonts: Google Fonts removed, system font stack (no self-hosted face).

### 10.5 Exports (run once each; outputs are gitignored)

```sh
cd web/app
export ASTRO_TELEMETRY_DISABLED=1 DO_NOT_TRACK=1 NODE_OPTIONS=--disable-warning=DEP0040
PREVIEW_PORT=4399 npm run export:pdf -- --filename=sok-web-edition     # needs dist/ (make web) first
npm run export:latex -- --filename=sok-web-edition
```

- PDF: `web/app/dist/sok-web-edition.pdf` (copied to `web/app/public/sok-web-edition.pdf`), 47 pages, 672 KB, Chromium print of the built page, PDF title set, no author.
  Set `PREVIEW_PORT`: the script defaults to 8080, which a rootless container occupied here; the script then started its preview on 8081 but fetched
  and printed whatever answered on 8080. Patch 13 binds the script's preview to `127.0.0.1` (the template used `--host`, all interfaces).
  It also writes `public/thumb.auto.{jpg,png}` (gitignored; not referenced because `seoThumbImage` is unset).
- LaTeX: `web/app/dist/sok-web-edition.tex` (148 KB, pandoc `--citeproc` path; `\author{}` empty). Patch 11 teaches the template's MDX-to-markdown step
  the generated JSX (string expressions, Glossary, HtmlEmbed, figure and caption, the reference list), so the text, tables, in-text `\hyperref` citations and
  128 labeled references come out; interactive content is replaced by the exporter's own placeholder line. `pdflatex` was not run (`--pdf` not given).
  The pandoc `Deprecated: --highlight-style` lines come from the template script's own flags. This `.tex` is a by-product, not the IEEE source.

### 10.6 Template upgrade path

```sh
git -C /home/notroot/Documents/research-article-template pull          # you update the clone; the HF remote is never contacted
sh web/tools/sync_local.sh /home/notroot/Documents/research-article-template            # dry run
sh web/tools/sync_local.sh /home/notroot/Documents/research-article-template --apply   # sync, post_sync.sh, apply_patches.sh, TEMPLATE_VERSION
cd web/app && npm install --ignore-scripts --package-lock-only && cd ../.. && make web
```

`post_sync.sh` deletes what sync re-adds and we never ship (agent docs, HF files, demos, importers, the template `LICENSE`, `.gitattributes`) and installs
`tools/AGENTS.web.md`. `apply_patches.sh` applies each `web/patches/*.patch` with zero fuzz, skips one already applied, and fails loudly when one no longer applies
(re-derive it, then `make_patches.sh <pristine template tree>`); it then re-runs `patches/package_json.mjs` (name, `private`, dropped dependencies and scripts,
the playwright pin, the `vendor`/`convert` scripts). Patched files: `_base.css`, `index.astro`, `embed-runtime.js`, `check-embed.mjs`, `Footer.astro`,
`Seo.astro`, `MetaColumns.astro`, `robots.txt`, `astro.config.mjs`, `sync-template.mjs`, `export-latex.mjs`, `extract-embeds.mjs`, `export-pdf.mjs`.

### 10.7 Deviations from sections 1 to 9, and why

1. `_article.mdx`, not `article.mdx`. Astro's content-collection scan warns `article.mdx must live in a content/... collection subdirectory` for any
   `.md(x)` at the root of `src/content`; only an underscore-prefixed path is exempt. The converter writes `_article.mdx`; patches 02, 11, 12 follow.
2. `cost_shift.json` (not `cost-shift.json`) in `assets/data`, and the SVG at `/assets/figures/cost_shift.svg` (not `/figures/`): the names the phase 2 brief gave.
3. `components.json` instead of `components.json` (stdlib has no YAML parser).
4. The line 477 Note has no `title="Limits"`: the paragraph keeps its own bold lead-in, so a title would print the word twice.
5. Removed beyond the doc: `remarkUnwrapCitationLinks` and its plugin (inert for `[@key]` we never emit, but it `console.log`s every link, hundreds of lines into the build log);
   `pagedjs` (only the book export used it; its chain `@babel/polyfill` and `core-js@2` caused npm deprecation warnings); the `prebuild` `generate-article-anatomy` step
   (banner data, unused) in favor of the D3 vendoring step; katex CSS import. `npm ci` runs with `--ignore-scripts`.
6. BibTeX special characters (`$ % & #`) are backslash-escaped in `bibliography.bib`: citation-js opens math mode on an unbalanced `$` and aborts the build.
7. Table 5.1's bold lead-in is emitted as a `figcaption` before its table (source order); a caption does not link its own table number.
8. LICENSE: the template `LICENSE` was removed from `web/` (it names its author); see section 8, item 1.
9. `web/Dockerfile` and `entrypoint.sh` are the unbuilt template files (after-acceptance only). Their `ENABLE_NOTION_IMPORT` default would `cd scripts/notion-importer`, which `post_sync.sh`
   deleted; build with `--build-arg ENABLE_NOTION_IMPORT=false ENABLE_LATEX_CONVERSION=false` (already the section 8 recommendation) and run `tools/paper_to_mdx.py` first.
10. Two ignore files named in section 2.4 (`.graphifyignore`, `.code-review-graphignore`) were not edited: they are pre-existing untracked files outside this change set.

## 11. Publication as built (2026-12-11)

### 11.1 Decision

On 2026-12-11 the owner chose, after being shown the IEEE S&P call-for-papers anonymity risk (a public, attributed
web edition of a manuscript under double-blind review), to publish the web edition immediately, fully public, under
their name, as the PRIMARY edition of the paper. This was an explicit, informed choice; the risk is accepted by the
owner and is not mitigated in this repository. The owner then decided that `paper.md` itself names the author:
it is the single canonical manuscript, with no build-time override. Its front matter line is now
`**Author:** Abel, T. K.` (README.md line 3, verbatim), `ieee/ieee.lua` passes that name to the IEEE template's
`\author{}` block, so the shipped `paper.pdf` shows it, and Appendix B's artifact sentence names the public repository
(https://github.com/tomkabel/google-botguard-security-research) instead of an anonymized artifact "given in the
submission form". The earlier statement in this section that those two lines stayed unchanged is superseded.

### 11.2 Hosting

The deployable output is `web/app/dist/`. It is hosted by copying that directory's contents into the site repo
(`/home/notroot/Documents/tomabel.ee`, GitHub Pages behind Cloudflare) at
`https://tomabel.ee/disclosures/why-vlms-break-client-side-anti-fraud/`; another agent does that copy. Rebuild:

```sh
make web         # converter, paper.pdf (pandoc build, only when stale), copy to the public dir, astro build
make web-check   # parity gate (128/128 citations, 52/52 headings, 0 unsourced numbers)
make web-verify  # serves dist under the base path (GitHub Pages layout) in headless Chromium and checks it
```

Astro is configured with `site: 'https://tomabel.ee'`, `base: '/disclosures/why-vlms-break-client-side-anti-fraud'`
and `trailingSlash: 'always'`. The build output is flat (`dist/index.html`, `dist/_astro/`, `dist/data/`, ...): the
base path is a prefix in every URL, not a directory in `dist/`, so the copy is `dist/*` into the site repo's
`disclosures/why-vlms-break-client-side-anti-fraud/`. Without the trailing slash GitHub Pages answers with a 301 to the
slash form, which is the canonical URL. Root-absolute paths were replaced: `index.astro` builds public-file URLs from
`import.meta.env.BASE_URL` (favicon, `scripts/`, `vendor/d3.min.js`); `embed-runtime.js` derives its site root from its
own `<script>` location, so the D3 URL and the `data/*.json` fetches follow the base; the converter writes the
`<noscript>` figure fallback with `BASE_URL`. `check:embed` serves at the host root and still passes because the
runtime is location-relative; the base-path behavior is covered by `make web-verify` (`web/tools/check_base_path.mjs`,
`serve_mirror.mjs`).

### 11.3 What was de-anonymized (section 8, item by item)

| 8.x | Status | What |
|---|---|---|
| 1 authors | done | The generated `authors` name is read from `paper.md`'s `**Author:**` line (single source; the converter refuses an "anonymous" value) and paired with the GitHub profile URL of the handle in README.md line 5, which is the only author field left in the `publication` block of `web/tools/components.json`. `make web-check` fails when the web author differs from `paper.md`'s. No email. |
| 1 affiliations | not applicable | README.md shows none; the field is omitted. |
| 1 `published` | done | `2026-12-11`, the publication date of this web edition, fixed in `components.json` so the build is deterministic. |
| 1 `doi` | not applicable | None exists. |
| 1 `licence` | done | CC BY 4.0, because the repository's own `LICENSE` file (tracked at the root) is CC BY 4.0; the footer "Reuse" block says so and links the licence. |
| 1 `links` | done | GitHub repository (README.md line 5) in the hero resources; the PDF is the hero button and a footer block. |
| 1 template `LICENSE` | done | Restored as `web/LICENSE` (CC BY 4.0, with its author's credit); `post_sync.sh` no longer deletes it. |
| 2 template credit | done | Footer credit names the template, its author and CC BY 4.0, with one outbound link (a hyperlink, not a load). |
| 2 `showPdf` | done, differently | `showPdf: true`, but the PDF is the IEEE build, not a web-typeset export: `make web` copies the pandoc output `paper.pdf` (built by the existing rule, rebuilt only when stale) to `web/app/public/paper.pdf`, never re-typeset. The Astro `export:pdf` script remains an unused convenience. |
| 3 Space README frontmatter | not applicable | No Hugging Face Space. |
| 4 thumbnail | done, differently | `web/app/public/social-preview.png` (1200x630), a Playwright screenshot of the built page's top (title, author, date, resources) from `web/tools/make_preview.mjs`; committed; `make web-preview` regenerates it, `node web/tools/make_preview.mjs --check` compares it. No `og:sync` (HF only). |
| 5 Docker build args | not applicable | `web/Dockerfile`, `entrypoint.sh`, `nginx.conf` stay unbuilt template files. |
| 6 Space creation and push | not applicable | Hosting is the site repo copy of 11.2. |
| 7 analytics | none | No analytics, telemetry or external CDN; Astro telemetry stays disabled. |
| 8 re-run gates | done | See 11.5. The anonymity grep list now excludes the author's handle and surname and permits the single credit link and `web/LICENSE`; it still forbids `jsdelivr|googleapis|gstatic|plot\.ly|unpkg|cdnjs` and every Hugging Face string other than that one link. |

Also changed from sections 1 to 10: `robots` meta `noindex,nofollow` removed; `public/robots.txt` is now `Allow: /` plus a
`Sitemap:` line (crawlers read only the host root `robots.txt`, so the site repo should carry that line in its own
file); `src/pages/sitemap.xml.ts` (hand-written, not template-owned) emits a one-URL sitemap from `site` and `base`; the
`MetaColumns` PDF link no longer carries the HF Pro text or a `download` attribute and points at `<base>/paper.pdf`.

Publishing is automated by `.github/workflows/web-publish.yml`: pull requests to `main` run `make web` and `make web-check`
only; a push to `main` that touches the paper, `web/`, `analysis/`, `figures/` or `measurement/results/` runs the same two
steps, then `scripts/sync-sok-edition.sh <dist>` inside a checkout of `tomkabel/tomabel.ee` (SSH deploy key, secret
`TOMABEL_DEPLOY_KEY`) and pushes the branch `sok-sync/<paper-sha>`. `paper.pdf` is git-ignored, so CI typesets it with a
checksum-pinned pandoc 3.11 and TeX Live from apt; `make` enforces the page limits there too. The steps shared by both jobs are in the local action
`.github/actions/web-build/`.

### 11.4 Metadata

`Seo.astro` (patched, template-owned) now writes: `<link rel="canonical">` and `og:url` (site + base + trailing slash),
Open Graph (`og:type=article`, title, description, image 1200x630 with alt, locale, site name = the host,
`article:published_time`, `article:author`, `article:tag`), Twitter `summary_large_image` with the same image,
Highwire Press tags (`citation_title`, `citation_author`, `citation_publication_date` as `2026/12/11`,
`citation_pdf_url`, `citation_abstract_html_url`, `citation_language`, `citation_keywords`) and JSON-LD
`ScholarlyArticle` (headline, description, `datePublished`, author `Person` with URL, keywords, canonical URL,
image, licence URL, PDF `encoding`). No `citation_journal_title` or conference field: there is no venue to name.
The Cite popover and footer BibTeX now read `Abel, T. K. (2026). "..."` and key `abel2026_...`.
Patched files (see `web/patches/`): `index.astro`, `embed-runtime.js`, `Footer.astro`, `Seo.astro`, `MetaColumns.astro`,
`robots.txt`, `astro.config.mjs`; regenerated with the same diff command as `make_patches.sh`, one file at a time, and
checked by applying each patch to the pristine template tree and comparing byte for byte.

### 11.5 Gates

Unchanged lines, from `docs/BUILD.md` (the build and gate list moved there from `README.md`, which is now the landing
page): `make web-check` still ends `web check OK: 128/128 citations matched, 52/52 section headings matched, 0 unsourced numbers`;
the author name and the date are not prose numbers and did not trip the number gate (front matter is compared on title,
description, authors and tags only), so no exclusion was added. `npm run check:embed -- --all` passes 3/3. `make web-verify`
reports 0 console errors, 0 failed requests, every request under the base path on 127.0.0.1, three embeds ready,
`paper.pdf` served as `application/pdf`, and the metadata above.

## 12. QA pass of 2026-12-11 (what changed, where it lives)

An outside QA report on the published edition (screenshots, Lighthouse and axe-core) was applied. Nothing in `paper.md` changed.

- **Order of the first screen.** `index.astro` passes the Hero the title only; `MetaColumns.astro` is now a one-line byline
  (author, date, read time, then PDF, Cite and the source link); the abstract is the first block of the article column
  (`<h2>Abstract</h2>`, left aligned, body size, 620 px measure, listed first in the contents rail).
- **Colour.** The template accent is 2.2:1 on the page in light mode and the embed palettes derive from it, so it is untouched.
  `web-edition.css` defines `--link-color` (`#a04300` light, the accent in dark mode; 5.4:1 or better and 8:1 or better) and uses it
  for links, citations, glossary terms and the focus ring (2 px).
- **Keyboard and landmarks.** A "Skip to content" link is the first tab stop; the mobile top bar is a labelled region (`Toc.astro`
  patch); each table's `.table-scroll` wrapper is `tabindex="0" role="region" aria-label="Table 5.3, scrollable"`
  (`plugins/rehype/web-edition-tables.mjs`; an unnumbered table is named from its caption, `Table: Mechanism matrix`, never given a
  number); `table-scroll.ts` fades the edge that still hides content. TOC links are at least 24 px tall.
- **Tables.** The empty corner cell of the Axis A/B table carries visually hidden text built from the paper's own axis labels
  (`table_corners` in `components.json`, sliced from `paper.md`); a first column that is bold in every row becomes `<th scope="row">`.
  Table captions are shown above the table, figure captions below the card, one caption per figure (the `caption` prop; the
  parity gate reads it). The two interactive companions of Tables 5.3 and 5.6 carry no figure number: "Figure 1" is the only
  figure the paper has.
- **Figures.** Reader-facing provenance (file and script names) moved into a collapsed "Data and code" disclosure per figure, still in
  the DOM. At 390 px Figure 1 is a compact grid (one-letter category codes, key in the legend, full text in each cell's accessible
  name) instead of 25 stacked rows; Figure 3 keeps its grid lines out of the labels and numbers. A wide table or figure stops at 960 px.
- **Speed.** `d3.min.js` is no longer in `<head>` (the embed runtime loads it when the first figure nears the viewport);
  `embed-runtime.js` is `defer`red behind an `Embed` queue stub in the single head script; Astro inlines the stylesheets
  (`build.inlineStylesheets: 'always'`).
- **Social card.** `web/tools/make_preview.mjs` renders a dedicated 1200x630 card (site name, title, author, date) from the generated
  front matter instead of screenshotting the page; `make web-preview` regenerates it, `--check` compares it.
- **Meta description.** `description`, `og:description` and `twitter:description` are the abstract's own first whole sentence(s)
  that fit in 200 characters; the JSON-LD carries the full abstract in `abstract`.
- **Patches.** `web/patches/` gained `18-Toc-astro.patch`; `02`, `03`, `06`, `07` and `09` were regenerated against the pristine
  template (`5313a10`) and all 18 patched files reproduce byte for byte from a pristine tree.
- **Review round 2 (2026-12-11).** `web/patches/` gained `19` to `24` (`ThemeToggle.astro`, `heading-anchors.ts`, `meta.ts`,
  `toc.ts`, `Glossary.astro`, `HtmlEmbed.astro`); `02`, `03`, `07`, `10` and `16` were regenerated. All 24 patched files reproduce byte for byte from the
  pristine template tree (`tools/make_patches.sh` regenerates the set). The patches: a malformed `#` fragment no longer stops the
  contents rail from starting; the theme toggle survives blocked storage and leaves a manual pick alone; "Copied" shows only after a
  copy that worked; the contents drawer hands focus back to its button on close; glossary terms open on keyboard focus and stay
  inside the viewport; the publication date is read in UTC; the PNG download stops its screen-capture stream when it fails; a failed
  D3 load can be retried. Button, heading and code-copy focus rings are in `web-edition.css`.
