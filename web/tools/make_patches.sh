#!/bin/sh
# Regenerates web/patches/NN-*.patch from the current (patched) web/ files against a pristine template tree.
# Use only when you edited a template-owned file on purpose:
#   git -C <template clone> archive HEAD | tar -x -C /tmp/template-pristine
#   sh web/tools/make_patches.sh /tmp/template-pristine
# Then re-run `sh web/tools/apply_patches.sh` on a fresh scaffold to prove the patches reproduce web/.
set -eu
WEB=$(cd "$(dirname "$0")/.." && pwd)
PRISTINE=${1:?usage: make_patches.sh <pristine template tree>}
FILES="app/src/styles/_base.css
app/src/pages/index.astro
app/public/scripts/embed-runtime.js
app/scripts/check-embed.mjs
app/src/components/Footer.astro
app/src/components/Seo.astro
app/src/components/MetaColumns.astro
app/public/robots.txt
app/astro.config.mjs
app/scripts/sync-template.mjs
app/scripts/export-latex.mjs
app/src/utils/extract-embeds.mjs
app/scripts/export-pdf.mjs"
i=0
rm -f "$WEB"/patches/*.patch
for f in $FILES; do
  i=$((i + 1))
  name=$(printf '%02d-%s.patch' "$i" "$(basename "$f" | tr . -)")
  /usr/bin/diff -u --label "a/$f" --label "b/$f" "$PRISTINE/$f" "$WEB/$f" > "$WEB/patches/$name" || true
  echo "$name"
done
