import json
import unittest
from agent import targets, validate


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
        card = dict(name="Demo", description="Extracts text", ai_role="product",
                    stack=[], features=[], architecture=[], roadmap=[],
                    status="building", evidence=["README: NLP"])
        self.assertIn("AI Lab", validate(json.dumps(card))["sections"])
        card["evidence"] = []
        with self.assertRaises(ValueError):
            validate(json.dumps(card))
