// Re-applies the local package.json edits (sync:template merges template scripts and versions back in).
// Usage: node patches/package_json.mjs <path/to/app/package.json>   (idempotent, deterministic)
import fs from 'node:fs';

const file = process.argv[2];
const pkg = JSON.parse(fs.readFileSync(file, 'utf8'));

pkg.name = 'sok-web-edition';
pkg.version = '0.0.0';
pkg.private = true;
pkg.description = 'Anonymous review build of the SoK web edition, generated from ../paper.md';
for (const k of ['keywords', 'homepage', 'repository', 'bugs', 'author']) delete pkg[k];

// Dependencies of features this edition turns off (mermaid, svelte, sitemap, math, book PDF export via pagedjs,
// whose dependency chain (@babel/polyfill, core-js 2) only produces npm deprecation warnings).
const dropDeps = ['pagedjs', 'astro-mermaid', 'mermaid', '@astrojs/svelte', 'svelte', '@astrojs/sitemap', 'remark-math', 'rehype-katex', 'katex'];
for (const sec of ['dependencies', 'devDependencies']) for (const d of dropDeps) delete pkg[sec]?.[d];

// Chromium 1248 is the installed browser revision; playwright 1.64.0 wants exactly that one.
pkg.devDependencies.playwright = '1.64.0';
pkg.devDependencies['playwright-core'] = '1.64.0';

// Scripts: drop HF-only, release, importer and banner-data scripts; add ours.
const dropScripts = ['og:sync', 'release:patch', 'release:minor', 'release:major', 'notion:import', 'latex:convert', 'banner:data', 'prebuild', 'export:pdf:book', 'export:pdf:book:simple', 'export:images'];
for (const s of dropScripts) delete pkg.scripts[s];
Object.assign(pkg.scripts, {
  vendor: 'node ../tools/vendor_d3.mjs',
  predev: 'npm run vendor',
  prebuild: 'npm run vendor',
  'precheck:embed': 'npm run vendor',
  preview: 'astro preview --port 8080 --host 127.0.0.1',
  convert: 'python3 -I ../tools/paper_to_mdx.py',
});
const scripts = {};
for (const k of Object.keys(pkg.scripts).sort()) scripts[k] = pkg.scripts[k];
pkg.scripts = scripts;
for (const sec of ['dependencies', 'devDependencies']) {
  pkg[sec] = Object.fromEntries(Object.entries(pkg[sec]).sort(([a], [b]) => a.localeCompare(b)));
}
fs.writeFileSync(file, JSON.stringify(pkg, null, 2) + '\n');
