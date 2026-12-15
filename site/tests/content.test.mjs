import test from 'node:test';
import assert from 'node:assert/strict';
import { posts, byId, topics, rewriteUrl, renderArticle, graph } from '../src/lib/content.mjs';

test('multiple topic memberships and reciprocal reading paths reach real posts', () => {
  for (const post of posts) {
    for (const topic of post.topics) assert.ok(topics.includes(topic));
    for (const prerequisite of post.prerequisites) {
      assert.ok(byId.get(prerequisite).followups.includes(post.id));
    }
    for (const followup of post.followups) {
      assert.ok(byId.get(followup).prerequisites.includes(post.id));
    }
  }
  assert.ok(byId.get('budgeted-agent-loop').topics.length > 1);
  assert.equal(graph.schema_version, 2);
});

test('GitHub links and local assets become website routes', () => {
  assert.equal(rewriteUrl('../budgeted-agent-loop/', 'agent-feedback-loop'), '/posts/budgeted-agent-loop/');
  assert.equal(rewriteUrl('../budgeted-agent-loop/README.md#example', 'agent-feedback-loop'), '/posts/budgeted-agent-loop/#example');
  assert.equal(rewriteUrl('./assets/diagram.webp', 'agent-feedback-loop'), '/post-assets/agent-feedback-loop/diagram.webp');
  assert.equal(rewriteUrl('https://arxiv.org/abs/2210.03629', 'agent-feedback-loop'), 'https://arxiv.org/abs/2210.03629');
  assert.equal(rewriteUrl('../../docs/metadata.md', 'agent-feedback-loop'), 'https://github.com/ytang07/cracking-gen-ai/blob/main/docs/metadata.md');
});

test('article rendering excludes generated navigation and duplicate title', () => {
  const html = renderArticle('# Title\n\n[Next](../budgeted-agent-loop/)\n\n![Diagram](assets/diagram.png)\n\n<!-- navigation:start -->\n## Footer\n<!-- navigation:end -->', 'agent-feedback-loop');
  assert.ok(html.includes('href="/posts/budgeted-agent-loop/"'));
  assert.ok(html.includes('src="/post-assets/agent-feedback-loop/diagram.png"'));
  assert.ok(!html.includes('<h1>'));
  assert.ok(!html.includes('Footer'));
});
