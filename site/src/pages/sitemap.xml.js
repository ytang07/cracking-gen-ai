import { posts, topics, types, sources, xml } from '../lib/content.mjs';
export function GET({ site }) {
  const routes = ['/', '/posts/', '/topics/', '/sources/', ...posts.map(p => `/posts/${p.id}/`), ...topics.map(t => `/topics/${t}/`), ...Object.keys(types).map(t => `/types/${t}/`), ...sources.map(s => `/sources/${s.id}/`)];
  return new Response(`<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">${routes.map(route => `<url><loc>${xml(new URL(route, site))}</loc></url>`).join('')}</urlset>`, { headers: { 'Content-Type': 'application/xml; charset=utf-8' } });
}
