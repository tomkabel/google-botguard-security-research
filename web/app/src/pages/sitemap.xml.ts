// Static sitemap with the single page of this edition, built from `site` + `base` (astro.config.mjs) and
// the `published` date of the generated front matter. Hand-written; not template-owned.
import type { APIRoute } from "astro";
import * as ArticleMod from "../content/_article.mdx";

export const GET: APIRoute = ({ site }) => {
  const root = `${import.meta.env.BASE_URL.replace(/\/+$/, "")}/`;
  const loc = new URL(root, site).toString();
  const published = String((ArticleMod as any).frontmatter?.published ?? "").slice(0, 10);
  const lastmod = published ? `<lastmod>${published}</lastmod>` : "";
  const body =
    `<?xml version="1.0" encoding="UTF-8"?>\n` +
    `<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n` +
    `  <url><loc>${loc}</loc>${lastmod}</url>\n` +
    `</urlset>\n`;
  return new Response(body, { headers: { "Content-Type": "application/xml; charset=utf-8" } });
};
