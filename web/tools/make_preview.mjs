// Renders the social preview card (1200x630): a dedicated card, not a screenshot of the page. It shows the paper title,
// the author, the date and the site name, with no UI controls. The text comes from the generated front matter
// (web/app/src/content/_article.mdx, itself generated from paper.md and components.json), so the card cannot drift from
// the paper. Run after `make web-convert` (or `make web`). The PNG is a committed source asset
// (web/app/public/social-preview.png), regenerated only when the title, author or date changes. Deterministic for one
// machine and font set: fixed viewport, no animation, no network.
//   node web/tools/make_preview.mjs            writes web/app/public/social-preview.png
//   node web/tools/make_preview.mjs --check    exits 1 when the committed PNG differs from a fresh render
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { APP, SITE, chromium } from './serve_mirror.mjs';

const OUT = path.join(APP, 'public', 'social-preview.png');
const ARTICLE = path.join(APP, 'src', 'content', '_article.mdx');
if (!fs.existsSync(ARTICLE)) throw new Error('web/app/src/content/_article.mdx is absent: run make web-convert first');

const front = fs.readFileSync(ARTICLE, 'utf8').split(/^---$/m)[1];
const field = (key) => {
  const m = front.match(new RegExp(`^${key}: (".*")$`, 'm'));
  if (!m) throw new Error(`front matter has no ${key}`);
  return JSON.parse(m[1]);
};
const title = field('title');
const published = field('published');
const author = JSON.parse(front.match(/^ {2}- name: (".*")$/m)[1]);
const siteName = new URL(SITE).host;
const esc = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');

const html = `<!doctype html><html lang="en"><meta charset="utf-8"><style>
*{box-sizing:border-box;margin:0;padding:0;animation:none!important;transition:none!important}
html,body{width:1200px;height:630px;background:#fff;overflow:hidden}
body{position:relative;font-family:"Source Sans Pro","Source Sans 3","Noto Sans",ui-sans-serif,system-ui,sans-serif;color:#1d1d1f}
.bar{position:absolute;left:0;top:0;bottom:0;width:22px;background:#ec956a}
.card{position:absolute;left:96px;right:84px;top:64px;bottom:64px;display:flex;flex-direction:column}
.kicker{font-size:30px;font-weight:600;letter-spacing:.02em;color:#a04300}
h1{margin-top:40px;font-size:70px;line-height:1.1;font-weight:700;letter-spacing:-.02em;text-wrap:balance}
.by{margin-top:auto;display:flex;align-items:baseline;gap:18px;font-size:34px;color:#3a3a3c}
.by strong{font-weight:700;color:#1d1d1f}
.by .sep{color:#8e8e93}
</style><body><div class="bar"></div><div class="card">
<div class="kicker">${esc(siteName)} · Interactive edition</div>
<h1>${esc(title)}</h1>
<div class="by"><strong>${esc(author)}</strong><span class="sep">·</span><span>${esc(published)}</span></div>
</div></body></html>`;

const browser = await chromium.launch();
try {
  const ctx = await browser.newContext({ viewport: { width: 1200, height: 630 }, deviceScaleFactor: 1, reducedMotion: 'reduce', colorScheme: 'light' });
  const page = await ctx.newPage();
  await page.setContent(html, { waitUntil: 'load' });
  await page.evaluate(() => document.fonts.ready);
  const png = await page.screenshot({ type: 'png', clip: { x: 0, y: 0, width: 1200, height: 630 } });
  const sha = (b) => crypto.createHash('sha256').update(b).digest('hex');
  if (process.argv.includes('--check')) {
    const have = fs.existsSync(OUT) ? sha(fs.readFileSync(OUT)) : 'absent';
    console.log(`preview: committed ${have.slice(0, 12)} fresh ${sha(png).slice(0, 12)}`);
    process.exitCode = have === sha(png) ? 0 : 1;
  } else {
    fs.writeFileSync(OUT, png);
    console.log(`preview: wrote ${path.relative(process.cwd(), OUT)} 1200x630 sha256 ${sha(png).slice(0, 16)}`);
  }
} finally {
  await browser.close();
}
