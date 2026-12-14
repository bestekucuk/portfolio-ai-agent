import json
import unittest
from agent import targets, validate, route, LIMITS


class AgentTest(unittest.TestCase):
    def test_baseline_and_unchanged(self):
        row = {"1": {"candidate": "Projects"}}
        self.assertEqual(targets(row, None), [])
        self.assertEqual(targets(row, row), [])

    def test_changes(self):
        rows = {"1": {"candidate": "Projects", "pushed_at": "today"},
                "2": {"candidate": "Review"}, "3": {"candidate": "Projects"}}
        self.assertEqual(targets(rows, {"1": {}, "4": {}}), ["1", "3"])

    def test_output(self):
        card = dict(scores=LIMITS.copy(), name="Demo", description="Extracts text", ai_role="product",
                    stack=[], features=[], architecture=[], roadmap=[],
                    status="building", evidence=["README: NLP"])
        self.assertIn("AI Lab", validate(json.dumps(card))["sections"])
        card["evidence"] = []
        with self.assertRaises(ValueError):
            validate(json.dumps(card))

    def test_routing(self):
        for score, expected in [(49, []), (50, ["Review"]), (69, ["Review"]),
                                (70, ["Projects"]), (84, ["Projects"]), (85, ["Featured Projects"])]:
            self.assertEqual(route(score, "tooling", []), expected)
        self.assertEqual(route(1, "product", []), ["AI Lab"])
        self.assertEqual(route(1, "none", ["portfolio-ai"]), ["AI Lab"])
        self.assertEqual(route(1, "none", ["portfolio-featured"]), ["Featured Projects"])
        self.assertEqual(route(100, "product", ["portfolio-hidden", "portfolio-featured"]), [])
        self.assertEqual(sum(LIMITS.values()), 100)

    def test_initial(self):
        rows = {"a": dict(candidate="Projects"), "b": dict(candidate="Projects", topics=["portfolio-hidden"])}
        self.assertEqual(targets(rows, rows, True), ["a"])
        self.assertEqual(targets(rows, rows), [])
