import json, tempfile, unittest
from pathlib import Path
from agent import LIMITS
from publish import publish

class Publication(unittest.TestCase):
    def test_review_boundary(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            def write(name, data):
                (folder / (name + ".json")).write_text(json.dumps(data))
            write("inventory", {"1": dict(full_name="owner/demo", candidate="Projects", topics=[])})
            write("cards", {"1": dict(name="Demo", description="Demo project", status="building",
                  ai_role="product", scores=LIMITS, architecture=[], stack=[], features=[],
                  roadmap=[], evidence=["README"])})
            feed = {}
            write("review", {"owner/demo": "ValueError"})
            with self.assertRaises(ValueError):
                publish(feed, "demo", folder, "owner")
            write("review", {})
            publish(feed, "demo", folder, "owner")
            self.assertEqual(feed["demo"]["sections"], ["Featured Projects", "AI Lab"])
            self.assertFalse({"scores", "evidence", "approval"} & feed["demo"].keys())
            publish(feed, "demo", folder, "owner", True)
            self.assertEqual(feed, {})
