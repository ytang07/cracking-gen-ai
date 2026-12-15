# Contributing

Write for engineers building and shipping agents. Help developers new to agents follow along by defining unfamiliar terms and using a concrete example. Show a step they can take toward production. Aim for 250 to 600 words; a blueprint can run longer when its algorithm needs explanation. Readers should be able to use a post without reading another one first.

## A good post

- Has a title that names the idea or practical result.
- Opens with a takeaway someone can quote with a link.
- Explains one idea through a concrete example, instruction fragment, algorithm, failure mode, or experiment.
- States when the idea applies and where it stops being useful.
- Links to primary sources and distinguishes their claims from your interpretation.
- Ends with a few related posts when useful.

Avoid unsupported performance claims, product promotion, and long introductions. We want the repository to earn stars by publishing posts people can use and share.

## Choose a type

| Type | Include |
| --- | --- |
| `mental-model` | Concept, worked example, limits |
| `skill-commentary` | Upstream link, local commentary, a copyable fragment, activation conditions |
| `pseudocode-blueprint` | Inputs, outputs, budget, algorithm, failure/stop paths |
| `production-pattern` | Failure scenario, mechanism, tradeoffs, verification |
| `research` | Question, primary evidence, interpretation, testable next step |

For skill commentary, link to the specific upstream `SKILL.md` when available. Pin a commit when discussing exact wording. Label original snippets as local examples; preserve attribution and check the upstream license before reproducing its text. Do not imply that a repository’s current contents were verified unless you checked them.

## Submit

1. Copy [the Markdown template](templates/post.md) and [the metadata template](templates/metadata.json) into `posts/<stable-id>/` as `README.md` and `metadata.json`.
2. Use a lowercase hyphenated ID. Keep it stable after publication so shared links keep working.
3. Reuse topic and source IDs from the [catalog](docs/catalog.md). New ones are welcome when they represent distinct concepts or sources.
4. Add `prerequisites` for reading that should come first, and `related` for optional connections. Record a prerequisite only on the dependent post; the build generates the reverse follow-up link. Prerequisites must not form cycles. Use a conceptual `builds-on` relationship when the reading is useful but optional.
5. Run `python3 scripts/catalog.py build`, `python3 scripts/catalog.py build --check`, and `python3 -m unittest discover -s tests`.
6. Include regenerated `docs/catalog.md`, `graph/graph.json`, and changed post navigation footers with your post. Edit article prose above the navigation markers; the build owns the footer. Reverse links are added to existing posts automatically.

CI checks metadata, links between posts, and generated artifacts. Editorial review checks whether the post is accurate, useful, and understandable on its own. Source URLs are citations, not a guarantee of freshness; review them when updating a post.
