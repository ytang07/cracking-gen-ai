#!/usr/bin/env python3
"""Validate, index, and query the Markdown collection using only the stdlib."""

import argparse
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
TYPES = {
    "mental-model": "Mental models",
    "skill-commentary": "Skill commentary",
    "pseudocode-blueprint": "Pseudocode blueprints",
    "production-pattern": "Production patterns",
    "research": "Research",
}
RELATIONS = {"builds-on", "complements", "contrasts-with"}
SOURCE_KINDS = {"paper", "repository", "documentation", "article"}
POST_FIELDS = {"id", "title", "summary", "type", "topics", "sources", "prerequisites", "related"}
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
NAV_START = "<!-- navigation:start -->"
NAV_END = "<!-- navigation:end -->"


def article_body(prose):
    if NAV_START not in prose and NAV_END not in prose:
        return prose.rstrip()
    require(prose.count(NAV_START) == 1 and prose.count(NAV_END) == 1,
            "navigation must have exactly one start and end marker")
    before, after = prose.split(NAV_START)
    _, trailing = after.split(NAV_END)
    require(not trailing.strip(), "generated navigation must be at the end of README")
    return before.rstrip()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def slug(value):
    return isinstance(value, str) and SLUG.fullmatch(value) is not None


def line(value):
    return isinstance(value, str) and bool(value.strip()) and "\n" not in value and "\r" not in value


def load_posts(root=ROOT):
    posts = []
    sources = {}
    for directory in sorted((root / "posts").iterdir()):
        if not directory.is_dir():
            continue
        context = f"posts/{directory.name}"
        try:
            post = json.loads((directory / "metadata.json").read_text(encoding="utf-8"))
            prose = (directory / "README.md").read_text(encoding="utf-8")
            article_body(prose)
            require(isinstance(post, dict) and set(post) == POST_FIELDS, "unexpected or missing metadata fields")
            require(slug(post["id"]) and post["id"] == directory.name, "id must match directory slug")
            require(line(post["title"]) and line(post["summary"]), "title and summary must be nonempty single lines")
            require(prose.startswith(f"# {post['title']}\n"), "README title must match metadata")
            require(isinstance(post["type"], str) and post["type"] in TYPES, "unknown post type")
            topics = post["topics"]
            require(isinstance(topics, list) and topics and all(slug(t) for t in topics), "topics must be a nonempty slug list")
            require(len(set(topics)) == len(topics), "duplicate topics")
            prerequisites = post["prerequisites"]
            require(isinstance(prerequisites, list) and all(slug(p) for p in prerequisites), "prerequisites must be a slug list")
            require(len(set(prerequisites)) == len(prerequisites), "duplicate prerequisites")
            require(post["id"] not in prerequisites, "post cannot be its own prerequisite")
            require(isinstance(post["sources"], list) and post["sources"], "sources must be a nonempty list")
            seen_sources = set()
            for source in post["sources"]:
                require(isinstance(source, dict) and set(source) == {"id", "title", "url", "kind"}, "invalid source fields")
                require(slug(source["id"]) and line(source["title"]), "invalid source id or title")
                require(line(source["url"]), "invalid source URL")
                url = urlparse(source["url"])
                require(url.scheme == "https" and bool(url.netloc) and not any(c.isspace() for c in source["url"]), "source URL must use HTTPS")
                require(isinstance(source["kind"], str) and source["kind"] in SOURCE_KINDS, "unknown source kind")
                require(source["id"] not in seen_sources, "duplicate source")
                seen_sources.add(source["id"])
                require(source["url"] in prose, "source URL must also appear in README")
                require(source["id"] not in sources or sources[source["id"]] == source, f"conflicting source: {source['id']}")
                sources[source["id"]] = source
            require(isinstance(post["related"], list), "related must be a list")
            seen_relations = set()
            for related in post["related"]:
                require(isinstance(related, dict) and set(related) == {"id", "relation"}, "invalid related fields")
                require(slug(related["id"]) and related["id"] != post["id"], "invalid related id or self-link")
                require(isinstance(related["relation"], str) and related["relation"] in RELATIONS, "unknown relation")
                pair = (related["id"], related["relation"])
                require(pair not in seen_relations, "duplicate relationship")
                seen_relations.add(pair)
            posts.append(post)
        except (OSError, ValueError) as error:
            raise ValueError(f"{context}: {error}") from error
    require(bool(posts), "collection contains no posts")
    ids = {post["id"] for post in posts}
    for post in posts:
        for prerequisite in post["prerequisites"]:
            require(prerequisite in ids, f"{post['id']}: missing prerequisite post {prerequisite}")
        for related in post["related"]:
            require(related["id"] in ids, f"{post['id']}: missing related post {related['id']}")
    # Prerequisite cycles cannot define a usable reading order. Kahn's algorithm
    # avoids recursion depth limits as the collection grows.
    dependents = {post_id: [] for post_id in ids}
    pending = {post["id"]: len(post["prerequisites"]) for post in posts}
    for post in posts:
        for prerequisite in post["prerequisites"]:
            dependents[prerequisite].append(post["id"])
    ready = [post_id for post_id, count in pending.items() if count == 0]
    visited = 0
    while ready:
        current = ready.pop()
        visited += 1
        for dependent in dependents[current]:
            pending[dependent] -= 1
            if pending[dependent] == 0:
                ready.append(dependent)
    require(visited == len(posts), "prerequisite cycle detected")
    return sorted(posts, key=lambda post: post["id"])


def navigation(posts):
    result = {post["id"]: {"prerequisites": sorted(post["prerequisites"]),
                           "followups": [], "related": []} for post in posts}
    for post in posts:
        for prerequisite in post["prerequisites"]:
            result[prerequisite]["followups"].append(post["id"])
        for connection in post["related"]:
            result[post["id"]]["related"].append(connection["id"])
            result[connection["id"]]["related"].append(post["id"])
    for entry in result.values():
        for key in entry:
            entry[key] = sorted(set(entry[key]))
        # Show each destination once, under the more specific reading-path label.
        entry["related"] = sorted(set(entry["related"]) - set(entry["prerequisites"]) - set(entry["followups"]))
    return result


def make_graph(posts):
    nodes = {}
    edges = set()
    links = navigation(posts)
    for post in posts:
        post_id = f"post:{post['id']}"
        nodes[post_id] = {
            "id": post_id, "kind": "post", "slug": post["id"],
            "title": post["title"], "summary": post["summary"], "type": post["type"],
            "path": f"posts/{post['id']}/README.md",
            "topics": sorted(post["topics"]),
            **links[post["id"]],
        }
        for topic in post["topics"]:
            topic_id = f"topic:{topic}"
            nodes[topic_id] = {"id": topic_id, "kind": "topic", "label": topic}
            edges.add((post_id, topic_id, "tagged-with"))
        for source in post["sources"]:
            source_id = f"source:{source['id']}"
            nodes[source_id] = {
                "id": source_id, "kind": "source", "slug": source["id"],
                "title": source["title"], "url": source["url"], "source_kind": source["kind"],
            }
            edges.add((post_id, source_id, "cites"))
        for related in post["related"]:
            edges.add((post_id, f"post:{related['id']}", related["relation"]))
        for prerequisite in post["prerequisites"]:
            edges.add((post_id, f"post:{prerequisite}", "prerequisite"))
            edges.add((f"post:{prerequisite}", post_id, "follow-up"))
    return {
        "schema_version": 2,
        "nodes": [nodes[key] for key in sorted(nodes)],
        "edges": [{"from": a, "to": b, "relation": relation} for a, b, relation in sorted(edges)],
    }


def md(value):
    """Escape metadata text used as a Markdown label or table cell."""
    return re.sub(r"([\\`*_{}\[\]<>|])", r"\\\1", value)


def post_link(post):
    return f"[{md(post['title'])}](../posts/{post['id']}/)"


def make_catalog(posts):
    lines = ["# Post catalog", "", "Generated from post metadata. Edit posts, then run `python3 scripts/catalog.py build`.", "", "## By type", ""]
    for kind, label in TYPES.items():
        lines.extend([f"### {label}", ""])
        for post in posts:
            if post["type"] == kind:
                lines.append(f"- {post_link(post)} — {md(post['summary'])}")
        lines.append("")
    lines.extend(["## By topic", "", "| Topic | Posts |", "| --- | --- |"])
    for topic in sorted({t for post in posts for t in post["topics"]}):
        links = ", ".join(post_link(post) for post in posts if topic in post["topics"])
        lines.append(f"| `{topic}` | {links} |")
    lines.extend(["", "## By source", "", "| Source ID | Primary source | Posts |", "| --- | --- | --- |"])
    sources = {source["id"]: source for post in posts for source in post["sources"]}
    for source_id, source in sorted(sources.items()):
        links = ", ".join(post_link(post) for post in posts if any(s["id"] == source_id for s in post["sources"]))
        source_link = f"[{md(source['title'])}](<{source['url']}>)"
        lines.append(f"| `{source_id}` | {source_link} | {links} |")
    return "\n".join(lines) + "\n"


def query(posts, *, topic=None, source=None, kind=None, related=None, prerequisites=None, followups=None):
    links = navigation(posts)
    neighbors = set()
    for target in (related, prerequisites, followups):
        if target:
            require(target in links, f"unknown related post: {target}")
    if related:
        neighbors = set().union(*links[related].values())
    return [post for post in posts
            if (not topic or topic in post["topics"])
            and (not source or any(s["id"] == source for s in post["sources"]))
            and (not kind or post["type"] == kind)
            and (not related or post["id"] in neighbors)
            and (not prerequisites or post["id"] in links[prerequisites]["prerequisites"])
            and (not followups or post["id"] in links[followups]["followups"])]


def render_post_navigation(post, links, by_id):
    lines = [NAV_START, "## Explore connected posts", "",
             "**Topics:** " + ", ".join(f"`{topic}`" for topic in sorted(post["topics"])), ""]
    for field, label in (("prerequisites", "Prerequisites"), ("followups", "Follow-ups"), ("related", "Related reading")):
        if not links[field]:
            continue
        lines.extend([f"### {label}", ""])
        for post_id in links[field]:
            other = by_id[post_id]
            lines.append(f"- [{md(other['title'])}](../{post_id}/) — {md(other['summary'])}")
        lines.append("")
    lines.append(NAV_END)
    return "\n".join(lines) + "\n"


def build(posts, root=ROOT, check=False):
    outputs = {
        root / "docs/catalog.md": make_catalog(posts),
        root / "graph/graph.json": json.dumps(make_graph(posts), ensure_ascii=False, indent=2) + "\n",
    }
    links = navigation(posts)
    by_id = {post["id"]: post for post in posts}
    for post in posts:
        path = root / "posts" / post["id"] / "README.md"
        outputs[path] = (article_body(path.read_text(encoding="utf-8")) + "\n\n"
                         + render_post_navigation(post, links[post["id"]], by_id))
    if check:
        stale = [str(path.relative_to(root)) for path, content in outputs.items()
                 if not path.exists() or path.read_text(encoding="utf-8") != content]
        require(not stale, f"generated files are stale: {', '.join(stale)}; run python3 scripts/catalog.py build")
    else:
        for path, content in outputs.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    builder = commands.add_parser("build", help="validate posts and generate catalog/graph")
    builder.add_argument("--check", action="store_true", help="check generated files without writing")
    finder = commands.add_parser("query", help="find posts; filters combine with AND")
    finder.add_argument("--topic")
    finder.add_argument("--source")
    finder.add_argument("--type", choices=TYPES)
    finder.add_argument("--related", help="post ID; finds direct incoming and outgoing neighbors")
    finder.add_argument("--prerequisites", help="post ID; finds its direct prerequisites")
    finder.add_argument("--followups", help="post ID; finds posts that require it")
    finder.add_argument("--json", action="store_true", help="emit full matching metadata")
    args = parser.parse_args()
    try:
        posts = load_posts()
        if args.command == "build":
            build(posts, check=args.check)
            print(f"{'Checked' if args.check else 'Built'} catalog and graph for {len(posts)} posts.")
        else:
            matches = query(posts, topic=args.topic, source=args.source, kind=args.type,
                            related=args.related, prerequisites=args.prerequisites, followups=args.followups)
            if args.json:
                print(json.dumps(matches, ensure_ascii=False, indent=2))
            else:
                for post in matches:
                    print(f"{post['id']}\t{post['title']}\tposts/{post['id']}/")
                if not matches:
                    print("No matching posts.")
    except (OSError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
