import { posts, xml } from '../lib/content.mjs';
export function GET({ site }) {
  const items = posts.map(post => `<item><title>${xml(post.title)}</title><link>${xml(new URL(`/posts/${post.id}/`, site))}</link><guid isPermaLink="true">${xml(new URL(`/posts/${post.id}/`, site))}</guid><description>${xml(post.summary)}</description>${post.topics.map(topic => `<category>${xml(topic)}</category>`).join('')}</item>`).join('');
  return new Response(`<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>Cracking Gen AI</title><link>${xml(site)}</link><description>Short, practical posts about building and shipping AI agents.</description>${items}</channel></rss>`, { headers: { 'Content-Type': 'application/rss+xml; charset=utf-8' } });
}
