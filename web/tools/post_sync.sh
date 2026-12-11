#!/bin/sh
# Removes template-owned files the anonymous review build never ships. Idempotent.
# Run after every scaffold or `sync:template` (sync_local.sh does it), before apply_patches.sh.
set -eu
WEB=$(cd "$(dirname "$0")/.." && pwd)
cd "$WEB"

# Template-repo root files and agent folders (HF deploy, release, importers, agent docs).
rm -rf .ai .cursor create-research-article scripts
rm -f CONTRIBUTING.md CLAUDE.md GEMINI.md LICENSE .gitattributes
# The template LICENSE names its author; the anonymity strip list covers that name.
# Attribution is restored at de-anonymization (docs/web-edition.md, section 8).
cp tools/AGENTS.web.md AGENTS.md

# Demo-only and Hugging Face-only app files.
rm -rf app/screenshots app/scripts/latex-importer app/scripts/notion-importer
rm -f app/scripts/sync-og-version.mjs app/scripts/generate-trackio-data.mjs app/scripts/jitter-trackio-data.mjs
rm -f app/scripts/generate-article-anatomy.mjs
rm -f app/public/apple-touch-icon.png app/public/favicon-32.png app/public/thumb.png app/public/hf-space-parent-listener.js
rm -f app/src/pages/dataviz.astro app/src/pages/banners.astro app/src/components/HfUser.astro
rm -rf app/src/components/demo app/plugins/astro app/plugins/remark/unwrap-citation-links.mjs
rm -f app/yarn.lock
rm -f app/src/content/article.mdx app/src/content/bibliography.bib   # template demo (article.mdx would also trigger an Astro warning); the converter writes _article.mdx and bibliography.bib

# Template demo content. src/content is preserved by sync:template, so this only matters at first scaffold;
# the generated files and hand-written embeds in web/app/src/content are ours and are not touched here.
rm -rf app/src/content/chapters/demo app/src/content/chapters/your-first-chapter.mdx
rm -rf app/src/content/assets/image app/src/content/assets/audio app/src/content/assets/sprites
(cd app/src/content/embeds 2>/dev/null && rm -rf arxiv demo smol-playbook typography \
  banner-constellation.html banner-gpu-cluster.html banner-groove.html banner-manuscript.html banner-tapestry.html banner.html \
  d3-bar.html d3-confusion-matrix.html d3-equation-editor.html d3-matrix.html d3-neural-network.html d3-pie-quad.html d3-pie.html \
  d3-scatter.html d3-umap-typography.html rope-demo.html sankey.html) || true
(cd app/src/content/assets/data 2>/dev/null && rm -f admin_seq_write.json article-anatomy.json attention_evals.csv attention_loss.csv \
  banner_visualisation_data.csv continuous-glider.png data.json font-sprite-mapping.json font-sprite.svg formatting_filters.csv \
  fsx_seq_write.json mnist-variant-model.json relevance_filters.csv root_seq_write.json scratch_seq_write.json typography_data.json vision.csv) || true
echo "post_sync: done"
