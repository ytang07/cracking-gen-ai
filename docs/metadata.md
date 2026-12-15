# Metadata and graph contract

Each post is a directory containing `README.md` and `metadata.json`. Metadata stays outside the prose so GitHub renders the post cleanly and tools can read JSON without a Markdown parser.

| Field | Meaning |
| --- | --- |
| `id` | Stable lowercase hyphenated slug, equal to the directory name |
| `title` | Human-readable title, equal to the first Markdown heading |
| `summary` | One shareable sentence |
| `type` | One of the five types listed in the contribution guide |
| `topics` | Nonempty list of unique topic slugs |
| `sources` | Nonempty list of source objects: `id`, `title`, `url`, `kind` |
| `prerequisites` | Unique post IDs that should be read before this post; may be empty |
| `related` | List of objects with `id` (another post) and `relation` |

Source kinds are `paper`, `repository`, `documentation`, and `article`. Give each specific resource its own source ID. Repeated source IDs must have identical title, URL, and kind. URLs must use HTTPS. Include sources in the post's prose so readers can find them without a query tool.

Relations are `builds-on`, `complements`, or `contrasts-with`. `builds-on` points from the dependent idea to its foundation. Other relations keep the author’s recorded direction; the related-post query follows both directions. Every relationship target must exist. Do not add self-links.

## Topics and reading paths

A post can belong to any number of topics. Topics are independent of its type, so a production pattern can appear under both `reliability` and `tool-use`.

Declare prerequisites on the dependent post only:

```json
{
  "topics": ["agent-loops", "budgets", "tool-use"],
  "prerequisites": ["agent-feedback-loop"]
}
```

In this example, readers should read `agent-feedback-loop` before the current post. The build lists the current post as a follow-up on `agent-feedback-loop`. A post may have multiple prerequisites and follow-ups. Each page lists its direct connections; readers can follow those links to trace a longer learning path.

Prerequisites must exist and cannot contain duplicates, self-links, or cycles. Optional related reading can contain cycles. `builds-on` describes a conceptual connection; `prerequisites` explicitly defines reading order.

GitHub posts get a generated footer between `<!-- navigation:start -->` and `<!-- navigation:end -->`, containing topics, prerequisites, follow-ups, and related reading. The author edits prose above it. The build writes reciprocal related-reading links even when only one post declares the connection.

On the website, the post nodes' `topics`, `prerequisites`, `followups`, and `related` arrays supply topic badges, the "Read first" section, and "Continue with" links. Render the article body above the navigation marker and let the site's layout render navigation from the graph. Each surface then shows the same connections once.

## Generated graph

`graph/graph.json` has `schema_version: 2`, a `nodes` array, and an `edges` array. Node IDs are namespaced to prevent collisions:

- `post:<id>` contains post metadata, a repository-relative `path`, and sorted navigation arrays whose entries are plain post/topic slugs.
- `topic:<id>` contains a topic’s slug as its label.
- `source:<id>` contains citation metadata.

Edges have `from`, `to`, and `relation`. A post points to each topic through `tagged-with`, to each source through `cites`, and to related posts through the editorial relation. A `cites` edge records provenance or further reading, without implying endorsement of every claim. Check the post's attribution to see which claims the source supports.

Each prerequisite declaration produces two edges: dependent to foundation with `prerequisite`, and foundation to dependent with `follow-up`. These are inverse views of the same connection, so count them once when counting learning-path connections.

The generator sorts nodes, edges, and catalog entries deterministically and omits build timestamps. `build --check` verifies that the catalog, graph, and navigation footers match the posts. The CLI queries canonical metadata directly, so rebuilding is not required to query a new draft. `--prerequisites <id>` finds direct prerequisites; `--followups <id>` finds direct dependents; `--related <id>` includes all three navigation categories.

This graph supports initial browsing and queries without a database. A future importer can map node IDs to database keys and edge relations to predicates without changing the posts.
