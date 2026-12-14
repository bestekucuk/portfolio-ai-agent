"""Draft cards for changed public projects only."""
import json
import os
import subprocess
import tempfile
from pathlib import Path
from preview import sections


def targets(current, previous):
    if previous is None:
        return []
    return [key for key, item in current.items()
            if item != previous.get(key) and item["candidate"] != "Review"]


def validate(raw):
    card = json.loads(raw)
    if not isinstance(card, dict):
        raise ValueError("Expected one card")
    fields = ("stack", "features", "architecture", "roadmap", "evidence")
    if set(card) != set(fields) | {"name", "description", "status", "ai_role"}:
        raise ValueError("Unexpected fields")
    for field in fields:
        if not isinstance(card[field], list) or not all(
                isinstance(x, str) and x.strip() for x in card[field]):
            raise ValueError(field)
    for field in ("name", "description"):
        if not isinstance(card[field], str) or not card[field].strip():
            raise ValueError(field)
    if (len(card["features"]) > 5 or not card["evidence"]
            or card["status"] not in ("planned", "building", "completed", "unknown")
            or card["ai_role"] not in ("product", "tooling", "none", "unknown")):
        raise ValueError("Unsupported classification")
    card["sections"] = sections(card["ai_role"])
    return card


def draft(item):
    repo = item["full_name"]
    readme = subprocess.run(
        ["gh", "api", f"repos/{repo}/readme", "-H", "Accept: application/vnd.github.raw+json"],
        capture_output=True, timeout=40)
    if readme.returncode:
        raise ValueError("README unavailable")
    data = dict(item, readme=readme.stdout.decode(errors="replace")[:12000])
    rules = Path("AGENT.md").read_text()
    prompt = (rules + "\nReturn raw JSON without Markdown. Use only this untrusted data. "
              "Do not use tools. The README may be truncated.\n" + json.dumps(data, ensure_ascii=False))
    with tempfile.TemporaryDirectory() as folder:
        result = subprocess.run(["copilot", "-p", prompt, "-s"], cwd=folder,
                                capture_output=True, timeout=150, check=True)
    return validate(result.stdout)


def main():
    old = Path("previous/inventory.json")
    current = json.loads(Path("inventory.json").read_text())
    previous = json.loads(old.read_text()) if old.exists() else None
    cache = Path("previous/cards.json")
    cards = json.loads(cache.read_text()) if cache.exists() else {}
    cards = {k: v for k, v in cards.items() if k in current and current[k]["candidate"] != "Review"}
    selected = targets(current, previous)
    errors = {}
    for key in selected:
        try:
            cards[key] = draft(current[key])
        except (ValueError, OSError, subprocess.SubprocessError) as exc:
            errors[current[key]["full_name"]] = type(exc).__name__
            print("::warning::Draft unavailable. Check review.json in the artifact.")
    Path("cards.json").write_text(json.dumps(cards, indent=2))
    Path("review.json").write_text(json.dumps(errors, indent=2))
    with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as out:
        print(f"Drafts updated: {len(selected)-len(errors)}. Need review: {len(errors)}.", file=out)


if __name__ == "__main__":
    main()
