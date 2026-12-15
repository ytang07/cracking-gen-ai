import { readFileSync } from 'node:fs';
import { extname } from 'node:path';
import { assets } from '../../lib/content.mjs';
export function getStaticPaths() { return assets().map(asset => ({ params: { asset: asset.route }, props: { path: asset.path } })); }
export function GET({ props }) {
  const types = { '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp', '.avif': 'image/avif', '.gif': 'image/gif', '.svg': 'image/svg+xml' };
  return new Response(readFileSync(props.path), { headers: { 'Content-Type': types[extname(props.path).toLowerCase()] || 'application/octet-stream' } });
}
