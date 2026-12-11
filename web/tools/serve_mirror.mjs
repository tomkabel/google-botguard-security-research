// Serves web/app/dist/ the way GitHub Pages serves it once copied into the site repo: the build is placed
// under <tmp>/<base>/ and nothing is served outside that directory (a root-absolute URL that ignores the
// base path therefore answers 404), a directory request without a trailing slash is redirected, and a
// directory answers with its index.html. Used by check_base_path.mjs and make_preview.mjs.
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import http from 'node:http';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';

export const APP = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', 'app');
export const DIST = path.join(APP, 'dist');
export const SITE = 'https://tomabel.ee';
export const BASE = '/disclosures/why-vlms-break-client-side-anti-fraud';
// playwright lives in web/app/node_modules (pinned 1.64.0, chromium 1248 installed).
export const { chromium } = createRequire(path.join(APP, 'package.json'))('playwright');

const TYPES = {
  '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css',
  '.json': 'application/json', '.svg': 'image/svg+xml', '.png': 'image/png', '.pdf': 'application/pdf',
  '.xml': 'application/xml', '.txt': 'text/plain; charset=utf-8', '.woff2': 'font/woff2',
};

export async function startMirror() {
  if (!fs.existsSync(path.join(DIST, 'index.html'))) throw new Error('web/app/dist is absent: run make web first');
  // canonical from the start (os.tmpdir() may sit behind a symlink), so the containment test compares like with like
  const root = fs.realpathSync(fs.mkdtempSync(path.join(os.tmpdir(), 'web-mirror-')));
  fs.cpSync(DIST, path.join(root, BASE), { recursive: true });
  const inside = (f) => { const rel = path.relative(root, f); return rel === '' || (!rel.startsWith('..') && !path.isAbsolute(rel)); };
  const server = http.createServer((req, res) => {
    let url, pathname;
    try {
      url = new URL(req.url, 'http://localhost');
      pathname = decodeURIComponent(url.pathname);        // a malformed %-escape answers 400 instead of ending the check
    } catch { res.writeHead(400, { 'content-type': 'text/plain' }).end('Bad request'); return; }
    let file = path.join(root, pathname);
    // contain the request in the mirrored tree: path.relative, not a string prefix, and the real path after symlinks
    if (!inside(path.resolve(file))) { res.writeHead(403).end(); return; }
    let st = fs.statSync(file, { throwIfNoEntry: false });
    if (st?.isDirectory()) {
      if (!pathname.endsWith('/')) { res.writeHead(301, { location: url.pathname + '/' + url.search }).end(); return; }
      file = path.join(file, 'index.html');
      st = fs.statSync(file, { throwIfNoEntry: false });
    }
    if (!st?.isFile()) { res.writeHead(404, { 'content-type': 'text/plain' }).end('Not found'); return; }
    if (!inside(fs.realpathSync(file))) { res.writeHead(403).end(); return; }
    const stream = fs.createReadStream(file);
    stream.on('open', () => {
      res.writeHead(200, { 'content-type': TYPES[path.extname(file)] || 'application/octet-stream' });
      stream.pipe(res);
    });
    stream.on('error', () => { if (res.headersSent) res.destroy(); else res.writeHead(500, { 'content-type': 'text/plain' }).end('Read error'); });
  });
  await new Promise((ok) => server.listen(0, '127.0.0.1', ok));
  const origin = `http://127.0.0.1:${server.address().port}`;
  return {
    origin, root, url: `${origin}${BASE}/`,
    close: () => new Promise((ok) => server.close(() => { fs.rmSync(root, { recursive: true, force: true }); ok(); })),
  };
}
