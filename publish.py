"""Publish one reviewed card without exposing internal scores or evidence."""
import json
import os
import re
from datetime import date
from pathlib import Path
from agent import eligible, validate


def publish(feed, repo, folder, owner, remove=False):
    if not re.fullmatch(r"[A-Za-z0-9_.-]+", repo) or repo in (".", ".."):
        raise ValueError("Use the repository name without the owner")
    if remove:
        del feed[repo]
        return
    read = lambda name: json.loads((folder / (name + ".json")).read_text())
    full = owner + "/" + repo
    key, item = next((k, v) for k, v in read("inventory").items() if v["full_name"] == full)
    if full in read("review") or not eligible(item):
        raise ValueError("Draft failed or repository is excluded")
    raw = read("cards")[key]
    for field in ("approval", "sections", "total"):
        raw.pop(field, None)
    card = validate(json.dumps(raw), item["topics"])
    sections = [s for s in card["sections"] if s != "Review"]
    if not sections:
        raise ValueError("No public destination. Check topics and scan again.")
    feed[repo] = {field: card[field] for field in
                  ("name", "description", "status", "stack", "features", "architecture", "roadmap")}
    feed[repo].update(sections=sections, date=date.today().strftime("%b %Y"))


if __name__ == "__main__":
    path = Path("feed.json")
    data = json.loads(path.read_text())
    publish(data, os.environ["PROJECT"], Path("draft"), os.environ["GITHUB_REPOSITORY_OWNER"],
            os.environ["OPERATION"] == "remove")
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
