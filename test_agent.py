import json
import unittest
import os
import re
import tempfile
from pathlib import Path
from unittest.mock import patch
import agent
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


    def test_markdown_score_limits(self):
        rules = Path("AGENT.md").read_text(encoding="utf-8")
        limits = re.findall(r"^- (\w+) \((\d+)\)", rules, re.MULTILINE)
        self.assertCountEqual([(key, int(cap)) for key, cap in limits], LIMITS.items())

    def test_failed_refresh_cannot_resurface(self):
        with tempfile.TemporaryDirectory() as folder, patch.dict(
                os.environ, INITIAL_SCAN="false", GITHUB_STEP_SUMMARY="summary"):
            original = Path.cwd()
            try:
                os.chdir(folder)
                old = Path("previous")
                old.mkdir()
                old.joinpath("inventory.json").write_text('{"1": {}}')
                old.joinpath("cards.json").write_text(
                    '{"1": {"total": 90, "sections": ["Featured Projects"]}}')
                Path("inventory.json").write_text(
                    '{"1": {"candidate": "Projects", "full_name": "owner/demo"}}')
                with patch.object(agent, "draft", side_effect=ValueError):
                    agent.main()
                self.assertIn("owner/demo", json.loads(Path("review.json").read_text()))
                self.assertEqual(json.loads(Path("cards.json").read_text()), {})
                self.assertEqual(json.loads(Path("shortlist.json").read_text()), [])
            finally:
                os.chdir(original)
