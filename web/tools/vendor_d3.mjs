// Copies the locally installed D3 build to app/public/vendor so no page or embed loads D3 from a CDN.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const app = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', 'app');
const src = path.join(app, 'node_modules', 'd3', 'dist', 'd3.min.js');
if (!fs.existsSync(src)) {
  console.error(`vendor_d3: ${src} not found (run npm ci first)`);
  process.exit(1);
}
const dst = path.join(app, 'public', 'vendor', 'd3.min.js');
fs.mkdirSync(path.dirname(dst), { recursive: true });
fs.copyFileSync(src, dst);
