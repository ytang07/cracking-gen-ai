import copy
import json
import tempfile
import unittest
from pathlib import Path

from scripts.catalog import build, load_posts, make_graph, navigation, query


class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.posts = load_posts()

    def write_fixture(self, root, posts):
        for post in posts:
            directory = root / "posts" / post["id"]
            directory.mkdir(parents=True)
            (directory / "metadata.json").write_text(json.dumps(post), encoding="utf-8")
            (directory / "README.md").write_text(
                f"# {post['title']}\n\n"
                + "\n".join(s["url"] for s in post["sources"])
                + "\n" + "\n".join(f"[Related](../{r['id']}/)" for r in post["related"]),
                encoding="utf-8",
            )

    def test_combined_filters(self):
        result = query(self.posts, topic="agent-loops", source="react", kind="pseudocode-blueprint")
        self.assertEqual([p["id"] for p in result], ["budgeted-agent-loop"])
        self.assertEqual(query(self.posts, topic="skills", source="react"), [])

    def test_related_query_traverses_incoming_links(self):
        result = query(self.posts, related="budgeted-agent-loop", kind="skill-commentary")
        self.assertEqual([p["id"] for p in result], ["skill-activation-boundary"])
        with self.assertRaisesRegex(ValueError, "unknown related post"):
            query(self.posts, related="missing")

    def test_graph_has_resolvable_namespaced_edges(self):
        graph = make_graph(self.posts)
        ids = {node["id"] for node in graph["nodes"]}
        self.assertEqual(len(ids), len(graph["nodes"]))
        for edge in graph["edges"]:
            self.assertIn(edge["from"], ids)
            self.assertIn(edge["to"], ids)
        self.assertIn({"from": "post:budgeted-agent-loop", "to": "post:agent-feedback-loop", "relation": "builds-on"}, graph["edges"])
        self.assertIn({"from": "post:budgeted-agent-loop", "to": "post:agent-feedback-loop", "relation": "prerequisite"}, graph["edges"])
        self.assertIn({"from": "post:agent-feedback-loop", "to": "post:budgeted-agent-loop", "relation": "follow-up"}, graph["edges"])
        self.assertEqual(graph, make_graph(list(reversed(self.posts))))

    def test_multiple_topics_and_prerequisites(self):
        posts = copy.deepcopy(self.posts)
        next(p for p in posts if p["id"] == "budgeted-agent-loop")["prerequisites"].append("skill-activation-boundary")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write_fixture(root, posts)
            posts = load_posts(root)
        self.assertEqual(len(query(posts, prerequisites="budgeted-agent-loop")), 2)
        for topic in ("agent-loops", "budgets", "tool-use"):
            self.assertIn("budgeted-agent-loop", [p["id"] for p in query(posts, topic=topic)])
        self.assertIn("budgeted-agent-loop", navigation(posts)["skill-activation-boundary"]["followups"])

    def test_prerequisite_query_and_reverse_followup(self):
        self.assertEqual([p["id"] for p in query(self.posts, prerequisites="budgeted-agent-loop")], ["agent-feedback-loop"])
        self.assertEqual([p["id"] for p in query(self.posts, followups="agent-feedback-loop")], ["budgeted-agent-loop"])
        self.assertEqual(query(self.posts, followups="skill-activation-boundary"), [])

    def test_invalid_prerequisites_are_rejected(self):
        for prerequisites, message in [(["missing"], "missing prerequisite post"),
                                       (["agent-feedback-loop"] * 2, "duplicate prerequisites"),
                                       (["budgeted-agent-loop"], "own prerequisite")]:
            posts = copy.deepcopy(self.posts)
            next(p for p in posts if p["id"] == "budgeted-agent-loop")["prerequisites"] = prerequisites
            with self.subTest(prerequisites=prerequisites), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                self.write_fixture(root, posts)
                with self.assertRaisesRegex(ValueError, message):
                    load_posts(root)

    def test_prerequisite_cycles_are_rejected(self):
        posts = copy.deepcopy(self.posts)
        next(p for p in posts if p["id"] == "agent-feedback-loop")["prerequisites"] = ["budgeted-agent-loop"]
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write_fixture(root, posts)
            with self.assertRaisesRegex(ValueError, "prerequisite cycle"):
                load_posts(root)

    def test_navigation_footers_update_both_posts_and_preserve_prose(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write_fixture(root, self.posts)
            foundation = root / "posts/agent-feedback-loop/README.md"
            original = foundation.read_text()
            build(self.posts, root)
            content = foundation.read_text()
            self.assertTrue(content.startswith(original.rstrip()))
            self.assertIn("### Follow-ups", content)
            self.assertIn("[A budgeted agent loop](../budgeted-agent-loop/)", content)
            build(self.posts, root)
            self.assertEqual(foundation.read_text(), content)
            posts = copy.deepcopy(self.posts)
            next(p for p in posts if p["id"] == "budgeted-agent-loop")["prerequisites"] = []
            with self.assertRaisesRegex(ValueError, "generated files are stale"):
                build(posts, root, check=True)
            build(posts, root)
            self.assertNotIn("### Follow-ups", foundation.read_text())

    def test_dangling_relationship_is_rejected(self):
        posts = copy.deepcopy(self.posts)
        posts[0]["related"] = [{"id": "missing", "relation": "builds-on"}]
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write_fixture(root, posts)
            with self.assertRaisesRegex(ValueError, "missing related post missing"):
                load_posts(root)

    def test_conflicting_source_is_rejected(self):
        posts = copy.deepcopy(self.posts)
        for post in posts:
            if post["id"] == "budgeted-agent-loop":
                post["sources"][0]["title"] = "A conflicting citation"
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write_fixture(root, posts)
            with self.assertRaisesRegex(ValueError, "conflicting source: react"):
                load_posts(root)

    def test_malformed_metadata_is_rejected_with_post_context(self):
        for field, value in [("topics", ["bad topic"]), ("type", []), ("sources", [])]:
            posts = copy.deepcopy(self.posts)
            posts[0][field] = value
            with self.subTest(field=field), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                self.write_fixture(root, posts)
                with self.assertRaisesRegex(ValueError, f"posts/{posts[0]['id']}:"):
                    load_posts(root)

    def test_check_detects_stale_outputs_without_writing(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write_fixture(root, self.posts)
            build(self.posts, root)
            build(self.posts, root, check=True)
            graph = root / "graph/graph.json"
            graph.write_text("stale", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "generated files are stale"):
                build(self.posts, root, check=True)
            self.assertEqual(graph.read_text(encoding="utf-8"), "stale")


if __name__ == "__main__":
    unittest.main()
