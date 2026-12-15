# Cracking Gen AI

Short posts for engineers building and shipping AI agents, with explanations for developers getting started. Learn the concepts, reuse skill instructions, implement a blueprint, or try a research experiment.

Each post explains one idea through a concrete example, with sources and related reading. You can read it on its own and share its directory URL, which opens directly in GitHub.

## Start here

| If you want to… | Read | Type |
| --- | --- | --- |
| Understand when an agent should act | [An agent is a feedback loop](posts/agent-feedback-loop/) | Mental model |
| Make reusable instructions easier to follow | [Give a skill an activation boundary](posts/skill-activation-boundary/) | Skill commentary |
| Implement a bounded agent loop | [A budgeted agent loop](posts/budgeted-agent-loop/) | Pseudocode blueprint |
| Handle retries around external writes | [Retries need an operation identity](posts/idempotent-tool-writes/) | Production pattern |
| Evaluate whether an agent completes useful work | [Evaluate the outcome, not just the answer](posts/outcome-evaluation/) | Research |

## Five kinds of posts

1. Mental models explain durable concepts through examples and their limits.
2. Skill commentary includes copyable instruction fragments and annotated links to upstream `SKILL.md` files.
3. Pseudocode blueprints give small algorithms with explicit inputs, stop conditions, and failure paths.
4. Production patterns describe guardrails and application patterns for a specific failure mode.
5. Research posts cover papers, open questions, and experiments, separating evidence from interpretation.

Browse the [catalog](docs/catalog.md) by type, topic, or source. Posts connect through those tags and explicit relationships in [graph.json](graph/graph.json).

## Read on the web

The Astro website in `site/` reads these same posts. It includes topic and source pages, search, reciprocal reading paths, RSS, and repository links.

```sh
npm ci
npm run dev
```

Build with `npm run build`; output goes to `site/dist/`. Follow the [Cloudflare deployment guide](docs/deployment.md) to publish it through Pages or Workers. Images can live beside each article in `posts/<id>/assets/`.

## Query the collection

The query tool requires only Python 3.10+:

```sh
python3 scripts/catalog.py query --topic agent-loops
python3 scripts/catalog.py query --type skill-commentary
python3 scripts/catalog.py query --source react --json
python3 scripts/catalog.py query --related agent-feedback-loop
python3 scripts/catalog.py query --prerequisites budgeted-agent-loop
python3 scripts/catalog.py query --followups agent-feedback-loop
```

Filters combine with AND. `--related` finds posts connected directly in either direction, including prerequisites and follow-ups. Every post can have multiple topics and prerequisites. Follow-ups are generated from the prerequisite declarations, so links stay reciprocal without editing two posts.

## Add a post

Start with the [contribution guide](CONTRIBUTING.md) and [post template](templates/post.md). Add a directory under `posts/` containing `README.md` and `metadata.json`, then regenerate the catalog:

```sh
python3 scripts/catalog.py build
python3 scripts/catalog.py build --check
python3 -m unittest discover -s tests
```

The [metadata contract](docs/metadata.md) defines how posts can be shared and queried. Markdown and JSON are the source of truth. Other sites, search indexes, or graph databases can consume the generated files.

Keep each contribution focused on an idea readers can apply. Repository content is licensed under [Apache 2.0](LICENSE); linked sources retain their own licenses.
