import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync, existsSync, statSync } from 'node:fs';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
const root = fileURLToPath(new URL('../dist/', import.meta.url));

function files(directory) {
  return readdirSync(directory, { withFileTypes: true }).flatMap(entry => entry.isDirectory() ? files(join(directory, entry.name)) : [join(directory, entry.name)]);
}

test('all built pages link to existing pages and assets', () => {
  for (const file of files(root).filter(path => path.endsWith('.html'))) {
    const html = readFileSync(file, 'utf8');
    for (const [, href] of html.matchAll(/(?:href|src)="([^"\s]+)"/g)) {
      if (!href.startsWith('/') || href.startsWith('//')) continue;
      const pathname = decodeURIComponent(href.split(/[?#]/)[0]);
      const target = join(root, pathname);
      assert.ok(existsSync(target), `${file} links to missing ${href}`);
      if (statSync(target).isDirectory()) assert.ok(existsSync(join(target, 'index.html')), `Missing index for ${href}`);
    }
  }
});

test('prerequisite and follow-up navigation are rendered on both pages', () => {
  const foundation = readFileSync(join(root, 'posts/agent-feedback-loop/index.html'), 'utf8');
  const blueprint = readFileSync(join(root, 'posts/budgeted-agent-loop/index.html'), 'utf8');
  assert.ok(foundation.includes('Continue with'));
  assert.ok(foundation.includes('href="/posts/budgeted-agent-loop/"'));
  assert.ok(blueprint.includes('Read first'));
  assert.ok(blueprint.includes('href="/posts/agent-feedback-loop/"'));
  assert.equal((blueprint.match(/<h1[^>]*>/g) || []).length, 1);
});

test('post images are copied without changing their contents', () => {
  const original = readFileSync(new URL('../../posts/agent-feedback-loop/assets/feedback-loop.svg', import.meta.url));
  const deployed = readFileSync(join(root, 'post-assets/agent-feedback-loop/feedback-loop.svg'));
  assert.deepEqual(deployed, original);
  assert.ok(readFileSync(join(root, 'posts/agent-feedback-loop/index.html'), 'utf8').includes('src="/post-assets/agent-feedback-loop/feedback-loop.svg"'));
});
