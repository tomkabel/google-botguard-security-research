// Renders the social preview image (1200x630) from the built page: the top of the web edition (title,
// author and date columns) in the light theme, without animation. The screenshot hides only the theme toggle,
// the abstract (it would be cut off mid-sentence at this size), the table of contents and the body; every
// pixel left is the page. Run after `make web`. The PNG is a committed source asset
// (web/app/public/social-preview.png), regenerated only when the title or author changes. Deterministic for
// one machine and font set: it is a screenshot of the page, not designed content.
//   node web/tools/make_preview.mjs            writes web/app/public/social-preview.png
//   node web/tools/make_preview.mjs --check    exits 1 when the committed PNG differs from a fresh render
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { APP, chromium, startMirror } from './serve_mirror.mjs';

const OUT = path.join(APP, 'public', 'social-preview.png');
const mirror = await startMirror();
const browser = await chromium.launch();
try {
  const ctx = await browser.newContext({ viewport: { width: 1200, height: 630 }, deviceScaleFactor: 1, reducedMotion: 'reduce', colorScheme: 'light' });
  const page = await ctx.newPage();
  await page.addInitScript(() => localStorage.setItem('theme', 'light'));
  await page.goto(mirror.url, { waitUntil: 'networkidle' });
  await page.evaluate(() => document.fonts.ready);
  await page.addStyleTag({ content: '*{animation:none!important;transition:none!important;caret-color:transparent!important}html{scroll-behavior:auto!important}#theme-toggle,.hero-desc,.content-grid,footer.footer{display:none!important}' });
  await page.evaluate(() => window.scrollTo(0, 0));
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
  await mirror.close();
}
