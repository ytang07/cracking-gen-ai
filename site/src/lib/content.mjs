import { readFileSync, readdirSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { join, relative, sep } from 'node:path';
import { Marked } from 'marked';

export const repoRoot = typeof __COLLECTION_ROOT__ !== 'undefined'
  ? __COLLECTION_ROOT__ : fileURLToPath(new URL('../../../', import.meta.url));
export const repository = 'https://github.com/ytang07/cracking-gen-ai';
export const types = {
  'mental-model': 'Mental models',
  'skill-commentary': 'Skill commentary',
  'pseudocode-blueprint': 'Pseudocode blueprints',
  'production-pattern': 'Production patterns',
  research: 'Research',
};
export const graph = JSON.parse(readFileSync(join(repoRoot, 'graph/graph.json'), 'utf8'));
const nodes = new Map(graph.nodes.filter(node => node.kind === 'post').map(node => [node.slug, node]));

export function rewriteUrl(href, postId) {
  if (!href || /^(?:[a-z][a-z0-9+.-]*:|\/\/|#|\/)/i.test(href)) return href;
  const related = href.match(/^\.\.\/([a-z0-9-]+)\/(?:README\.md)?([#?].*)?$/);
  if (related) return `/posts/${related[1]}/${related[2] || ''}`;
  if (href.startsWith('assets/') || href.startsWith('./assets/')) {
    return `/post-assets/${postId}/${href.replace(/^\.\//, '').slice('assets/'.length)}`;
  }
  // Other repository-relative references remain useful from the website.
  const url = new URL(href, `${repository}/blob/main/posts/${postId}/`);
  return url.href;
}

export function renderArticle(markdown, postId) {
  const body = markdown.split('<!-- navigation:start -->')[0].replace(/^# [^\n]+\n/, '').trim();
  const processor = new Marked();
  const headings = new Map();
  processor.use({ renderer: { heading({ tokens, depth, text }) {
    const base = text.toLowerCase().replace(/[^\p{L}\p{N}\s-]/gu, '').trim().replace(/\s+/g, '-');
    const count = headings.get(base) || 0;
    headings.set(base, count + 1);
    return `<h${depth} id="${base}${count ? `-${count}` : ''}">${this.parser.parseInline(tokens)}</h${depth}>\n`;
  } }, walkTokens(token) {
    if (token.type === 'link' || token.type === 'image') token.href = rewriteUrl(token.href, postId);
  }});
  return processor.parse(body);
}

export const posts = readdirSync(join(repoRoot, 'posts'), { withFileTypes: true })
  .filter(entry => entry.isDirectory())
  .map(entry => {
    const directory = join(repoRoot, 'posts', entry.name);
    const metadata = JSON.parse(readFileSync(join(directory, 'metadata.json'), 'utf8'));
    const node = nodes.get(metadata.id);
    if (!node) throw new Error(`Missing graph node for ${metadata.id}; run python3 scripts/catalog.py build`);
    return { ...metadata, followups: node.followups, relatedIds: node.related,
      html: renderArticle(readFileSync(join(directory, 'README.md'), 'utf8'), metadata.id) };
  }).sort((a, b) => a.title.localeCompare(b.title));

export const byId = new Map(posts.map(post => [post.id, post]));
export const topics = [...new Set(posts.flatMap(post => post.topics))].sort();
export const sources = [...new Map(posts.flatMap(post => post.sources).map(source => [source.id, source])).values()]
  .sort((a, b) => a.title.localeCompare(b.title));

export function assets() {
  const result = [];
  function walk(directory, base, postId) {
    for (const entry of readdirSync(directory, { withFileTypes: true })) {
      const path = join(directory, entry.name);
      if (entry.isDirectory()) walk(path, base, postId);
      else if (entry.isFile()) result.push({ path, route: `${postId}/${relative(base, path).split(sep).join('/')}` });
    }
  }
  for (const entry of readdirSync(join(repoRoot, 'posts'), { withFileTypes: true })) {
    if (!entry.isDirectory()) continue;
    const base = join(repoRoot, 'posts', entry.name, 'assets');
    try { walk(base, base, entry.name); }
    catch (error) { if (error.code !== 'ENOENT') throw error; }
  }
  return result;
}

export function xml(value) {
  return String(value).replace(/[<>&"']/g, char => ({ '<': '&lt;', '>': '&gt;', '&': '&amp;', '"': '&quot;', "'": '&apos;' })[char]);
}
