// Verifies the built site under its public base path, the way GitHub Pages serves it after the copy into the
// site repo (see serve_mirror.mjs): loads the page in headless Chromium and fails on any console error, page
// error, failed or 4xx/5xx request, request outside the base path or outside 127.0.0.1, embed that did not
// render, missing or non-PDF paper.pdf, or missing canonical / social / Highwire / JSON-LD metadata.
//   node web/tools/check_base_path.mjs      (after make web)
import { BASE, SITE, chromium, startMirror } from './serve_mirror.mjs';

const fails = [];
const check = (ok, msg) => { if (!ok) fails.push(msg); return ok; };
const mirror = await startMirror();
let browser;
try {
  browser = await chromium.launch();      // inside the try: the temporary mirror is removed even when Chromium does not start
  const page = await (await browser.newContext({ viewport: { width: 1280, height: 900 } })).newPage();
  const consoleErrors = [], failed = [], requests = [], bad = [];
  page.on('console', (m) => { if (m.type() === 'error') consoleErrors.push(m.text()); });
  page.on('pageerror', (e) => consoleErrors.push(`pageerror: ${e.message}`));
  page.on('requestfailed', (r) => failed.push(`${r.url()} ${r.failure()?.errorText}`));
  page.on('request', (r) => requests.push(r.url()));
  page.on('response', (r) => { if (r.status() >= 400) bad.push(`${r.status()} ${r.url()}`); });

  const resp = await page.goto(mirror.url, { waitUntil: 'networkidle' });
  check(resp.status() === 200, `page status ${resp.status()}`);
  // the base path without its trailing slash must redirect to the directory index, as GitHub Pages does
  const noSlash = await page.request.get(`${mirror.origin}${BASE}`, { maxRedirects: 0 });
  check(noSlash.status() === 301 && noSlash.headers().location === `${BASE}/`, `no-slash redirect: ${noSlash.status()} ${noSlash.headers().location}`);

  // scroll through the page so lazy embeds mount, then wait for every embed
  await page.evaluate(async () => {
    for (let y = 0; y < document.body.scrollHeight; y += 700) { window.scrollTo(0, y); await new Promise((r) => setTimeout(r, 60)); }
    window.scrollTo(0, 0);
  });
  const embeds = await page.evaluate(async () => {
    await window.Embed.whenReady(20000);
    return Array.from(document.querySelectorAll('.html-embed')).map((f) => {
      const root = f.querySelector('[data-embed-status]');
      return { id: f.id, status: root?.dataset.embedStatus ?? 'none', shapes: f.querySelectorAll('.html-embed__card *').length };
    });
  });
  check(embeds.length === 3, `embeds found: ${embeds.length}`);
  for (const e of embeds) check(e.status === 'ready' && e.shapes > 40, `embed ${e.id}: status ${e.status}, ${e.shapes} nodes`);

  const meta = await page.evaluate(() => {
    const m = (sel) => Array.from(document.querySelectorAll(sel)).map((e) => e.getAttribute('content') ?? e.getAttribute('href'));
    const pdfLinks = Array.from(document.querySelectorAll('a[href$="paper.pdf"]')).map((a) => a.href);
    return {
      canonical: m('link[rel=canonical]'), robots: m('meta[name=robots]'), ogUrl: m('meta[property="og:url"]'), ogImage: m('meta[property="og:image"]'),
      twitterCard: m('meta[name="twitter:card"]'), twitterImage: m('meta[name="twitter:image"]'),
      cTitle: m('meta[name=citation_title]'), cAuthor: m('meta[name=citation_author]'), cDate: m('meta[name=citation_publication_date]'), cPdf: m('meta[name=citation_pdf_url]'),
      jsonld: Array.from(document.querySelectorAll('script[type="application/ld+json"]')).map((s) => JSON.parse(s.textContent)),
      pdfLinks, header: !!document.querySelector('header.meta a[href$="paper.pdf"]'), footer: !!document.querySelector('footer a[href$="paper.pdf"]'),
      refs: document.querySelectorAll('footer li[id^="bib-r"]').length,
    };
  });
  const canon = `${SITE}${BASE}/`;
  check(meta.canonical.length === 1 && meta.canonical[0] === canon, `canonical ${meta.canonical}`);
  check(meta.robots.length === 0, `robots meta present: ${meta.robots}`);
  check(meta.ogUrl[0] === canon, `og:url ${meta.ogUrl}`);
  check(meta.ogImage[0] === `${canon}social-preview.png`, `og:image ${meta.ogImage}`);
  check(meta.twitterCard[0] === 'summary_large_image' && meta.twitterImage[0] === `${canon}social-preview.png`, `twitter card ${meta.twitterCard} ${meta.twitterImage}`);
  check(meta.cTitle.length === 1 && meta.cAuthor.length === 1 && (meta.cTitle[0] ?? '').trim() !== '' && (meta.cAuthor[0] ?? '').trim() !== '' && /^\d{4}\/\d\d\/\d\d$/.test(meta.cDate[0] ?? ''), `highwire ${JSON.stringify([meta.cTitle, meta.cAuthor, meta.cDate])}`);
  check(meta.cPdf[0] === `${canon}paper.pdf`, `citation_pdf_url ${meta.cPdf}`);
  const ld = meta.jsonld[0] ?? {};
  check(ld['@type'] === 'ScholarlyArticle' && ld.author?.[0]?.name && ld.url === canon, `json-ld ${JSON.stringify(ld).slice(0, 160)}`);
  check(meta.header && meta.footer, `pdf link in header: ${meta.header}, footer: ${meta.footer}`);
  check(meta.refs === 128, `references in footer: ${meta.refs}`);

  // every URL under the site's own paths must be fetched from the mirror: PDF, preview image, sitemap, robots
  const get = async (p) => page.request.get(`${mirror.origin}${p}`);
  // the PDF links a reader clicks (header and footer) must resolve to the path that is fetched here
  for (const u of meta.pdfLinks) {
    const x = new URL(u);
    check((x.origin === mirror.origin || x.origin === SITE) && x.pathname === `${BASE}/paper.pdf`, `pdf link target ${u}`);
  }
  check(meta.pdfLinks.length >= 2, `pdf links found: ${meta.pdfLinks.length}`);
  const pdf = await get(`${BASE}/paper.pdf`);
  const pdfBody = await pdf.body();
  check(pdf.status() === 200 && /pdf/.test(pdf.headers()['content-type']) && pdfBody.subarray(0, 5).toString() === '%PDF-', `paper.pdf ${pdf.status()} ${pdf.headers()['content-type']}`);
  for (const p of ['social-preview.png', 'sitemap.xml', 'robots.txt', 'favicon.svg']) {
    const r = await get(`${BASE}/${p}`);
    check(r.status() === 200, `${p} ${r.status()}`);
  }
  const sm = await (await get(`${BASE}/sitemap.xml`)).text();
  check(sm.includes(`<loc>${canon}</loc>`), `sitemap loc: ${sm.slice(0, 200)}`);

  const outside = requests.filter((u) => { const x = new URL(u); return x.origin !== mirror.origin || !x.pathname.startsWith(`${BASE}/`); });
  check(consoleErrors.length === 0, `console errors: ${consoleErrors.join(' | ')}`);
  check(failed.length === 0, `failed requests: ${failed.join(' | ')}`);
  check(bad.length === 0, `4xx/5xx responses: ${bad.join(' | ')}`);
  check(outside.length === 0, `requests outside ${BASE}/ or ${mirror.origin}: ${outside.join(' | ')}`);

  console.log(`base-path check: ${mirror.url}`);
  console.log(`  requests=${requests.length} (all under ${BASE}/ on 127.0.0.1: ${outside.length === 0}), console errors=${consoleErrors.length}, failed requests=${failed.length}, 4xx/5xx=${bad.length}`);
  console.log(`  embeds: ${embeds.map((e) => `${e.id}=${e.status}`).join(', ')}`);
  console.log(`  paper.pdf: HTTP ${pdf.status()} ${pdf.headers()['content-type']} ${pdfBody.length} bytes; links: ${meta.pdfLinks.map((u) => new URL(u).pathname).join(', ')}`);
  console.log(`  canonical=${meta.canonical[0]} og:image=${meta.ogImage[0]} citation_pdf_url=${meta.cPdf[0]}`);
} finally {
  await browser?.close();
  await mirror.close();
}
if (fails.length) { console.error('base-path check FAILED:\n  ' + fails.join('\n  ')); process.exit(1); }
console.log('base-path check OK');
