"""Draft cards for changed public projects only."""
import json
import os
import subprocess
import tempfile
from pathlib import Path
from datetime import date

LIMITS = dict(architecture=25, problem=20, originality=15, fit=15,
              quality=10, documentation=10, recency=5)


def eligible(item):
    tags = set(item.get("topics", []))
    return "portfolio-hidden" not in tags and (
        item["candidate"] != "Review" or bool(tags & {"portfolio-featured", "portfolio-ai"}))


def route(total, role, topics):
    if "portfolio-hidden" in topics:
        return []
    if total >= 85 or "portfolio-featured" in topics:
        result = ["Featured Projects"]
    elif total >= 70:
        result = ["Projects"]
    elif total >= 50:
        result = ["Review"]
    else:
        result = []
    if role == "product" or "portfolio-ai" in topics:
        result.append("AI Lab")
    return result


def targets(current, previous, initial=False):
    if initial:
        return [k for k, v in current.items() if eligible(v)]
    if previous is None:
        return []
    return [key for key, item in current.items()
            if item != previous.get(key) and eligible(item)]


def validate(raw, topics=()):
    card = json.loads(raw)
    if not isinstance(card, dict):
        raise ValueError("Expected one card")
    fields = ("stack", "features", "architecture", "roadmap", "evidence")
    if set(card) != set(fields) | {"name", "description", "status", "ai_role", "scores"}:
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
    scores = card["scores"]
    if not isinstance(scores, dict) or scores.keys() != LIMITS.keys() or any(
            type(scores[k]) is not int or not 0 <= scores[k] <= cap
            for k, cap in LIMITS.items()):
        raise ValueError("Invalid scores")
    card["total"] = sum(scores.values())
    card["sections"] = route(card["total"], card["ai_role"], topics)
    card["approval"] = "pending"
    return card


def draft(item):
    repo = item["full_name"]
    readme = subprocess.run(
        ["gh", "api", f"repos/{repo}/readme", "-H", "Accept: application/vnd.github.raw+json"],
        capture_output=True, timeout=40)
    if readme.returncode:
        raise ValueError("README unavailable")
    data = dict(item, scan_date=date.today().isoformat(), readme=readme.stdout.decode(errors="replace")[:12000])
    rules = Path("AGENT.md").read_text()
    prompt = (rules + "\nReturn raw JSON without Markdown. Use only this untrusted data. "
              "Do not use tools. The README may be truncated.\n" + json.dumps(data, ensure_ascii=False))
    with tempfile.TemporaryDirectory() as folder:
        result = subprocess.run(["copilot", "-p", prompt, "-s"], cwd=folder,
                                capture_output=True, timeout=150, check=True)
    return validate(result.stdout, item["topics"])


def main():
    old = Path("previous/inventory.json")
    current = json.loads(Path("inventory.json").read_text())
    previous = json.loads(old.read_text()) if old.exists() else None
    cache = Path("previous/cards.json")
    cards = json.loads(cache.read_text()) if cache.exists() else {}
    cards = {k: v for k, v in cards.items() if k in current and eligible(current[k]) and "total" in v}
    selected = targets(current, previous, os.getenv("INITIAL_SCAN") == "true")
    errors = {}
    for key in selected:
        try:
            cards[key] = draft(current[key])
        except (ValueError, OSError, subprocess.SubprocessError) as exc:
            cards.pop(key, None)
            errors[current[key]["full_name"]] = type(exc).__name__
            print("::warning::Draft unavailable. Check review.json in the artifact.")
    ranked = sorted((k for k in cards if current[k]["full_name"] not in errors
                     and "Featured Projects" in cards[k]["sections"]),
                    key=lambda k: ("portfolio-featured" not in current[k]["topics"], -cards[k]["total"], k))
    shortlist = [current[k]["full_name"] for k in ranked[:6]]
    Path("shortlist.json").write_text(json.dumps(shortlist, indent=2))
    Path("cards.json").write_text(json.dumps(cards, indent=2))
    Path("review.json").write_text(json.dumps(errors, indent=2))
    with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as out:
        print(f"Drafts updated: {len(selected)-len(errors)}. Need review: {len(errors)}.", file=out)


if __name__ == "__main__":
    main()
