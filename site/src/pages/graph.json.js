import { graph } from '../lib/content.mjs';
export function GET() { return new Response(JSON.stringify(graph), { headers: { 'Content-Type': 'application/json; charset=utf-8' } }); }
