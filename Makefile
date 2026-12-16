# paper.pdf: IEEE S&P submission build (IEEEtran compsoc, see docs/venue.md).
# ieee/ieee.lua maps the markdown structure onto IEEEtran; ieee/template.tex maps the Unicode
# symbols used in the text (✓ ✗ ∼ × € …) for pdflatex.
paper.pdf: paper.md ieee/ieee.lua ieee/template.tex
	mkdir -p build
	pandoc --from=markdown+autolink_bare_uris paper.md -o build/paper.tex --lua-filter ieee/ieee.lua --template ieee/template.tex --syntax-highlighting=none
	cd build && pdflatex -interaction=nonstopmode -halt-on-error paper.tex >/dev/null && pdflatex -interaction=nonstopmode -halt-on-error paper.tex >/dev/null
	cp build/paper.pdf paper.pdf
	@python3 ieee/pages.py build/paper.pdf

.PHONY: clean numbers artifact
clean:
	rm -rf paper.pdf build/paper.* build/artifact.zip

numbers:
	python3 analysis/cost_model.py
	python3 analysis/screen_corpus.py audit
	python3 measurement/analyze.py --check-archive

# Artifact export: tracked files only; HEAD^{tree} so the zip carries no commit id, history or author metadata.
artifact:
	mkdir -p build
	git archive --format=zip -o build/artifact.zip HEAD^{tree} analysis measurement ieee docs paper.md Makefile

# Web edition (public build, published at https://tomabel.ee/disclosures/why-vlms-break-client-side-anti-fraud/ by
# copying web/app/dist/ into the site repo; see docs/web-edition.md). Generated from paper.md, never hand-edited.
# No telemetry: every npm invocation runs with ASTRO_TELEMETRY_DISABLED=1.
WEB_ENV := env ASTRO_TELEMETRY_DISABLED=1 DO_NOT_TRACK=1 PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1 NODE_OPTIONS=--disable-warning=DEP0040 BROWSERSLIST_IGNORE_OLD_DATA=1

.PHONY: web web-dev web-check web-convert web-verify web-preview
web-convert:
	python3 -I web/tools/paper_to_mdx.py

web/app/node_modules/.package-lock.json: web/app/package-lock.json web/app/package.json
	cd web/app && $(WEB_ENV) npm ci --ignore-scripts --no-audit --no-fund

# The PDF edition shipped next to the web build is the IEEE build above, copied unchanged (never re-typeset).
web/app/public/paper.pdf: paper.pdf
	cp paper.pdf web/app/public/paper.pdf

web: web-convert web/app/node_modules/.package-lock.json web/app/public/paper.pdf
	cd web/app && $(WEB_ENV) npm run build

web-dev: web-convert web/app/node_modules/.package-lock.json
	cd web/app && $(WEB_ENV) npm run dev -- --host 127.0.0.1

# Compare the EXISTING generated web content with paper.md (citations, headings, numbers). Does not regenerate:
# `make web` is what regenerates. Fails if the generated content is absent.
web-check:
	@test -f web/app/src/content/_article.mdx -a -f web/app/src/content/bibliography.bib -a -d web/app/src/content/chapters || { echo "web-check: generated web content is absent; run make web first"; exit 1; }
	python3 -I web/tools/check_parity.py

# Serves web/app/dist under its public base path (GitHub Pages semantics) and checks it in headless Chromium:
# no console error or failed request, every URL under the base path, numbered tables linked, paper.pdf served, metadata.
web-verify:
	node web/tools/check_base_path.mjs

# Regenerates the committed social preview image web/app/public/social-preview.png from the built page.
web-preview:
	node web/tools/make_preview.mjs
