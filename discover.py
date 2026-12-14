"""Compare public repositories owned by the workflow owner."""
import json
import os
import subprocess
from pathlib import Path

AI = {"ai","ai-agent","llm","machine-learning","deep-learning","nlp","rag",
      "artificial-intelligence","generative-ai","computer-vision","ai-lab"}

def scan(repos, previous, owner):
    result = {}
    for repo in repos:
        if repo["owner"]["login"].lower() != owner.lower() or repo["private"]:
            continue
        key = str(repo["id"])
        topics = sorted(repo.get("topics") or [])
        item = {field: repo[field] for field in
                ("full_name","default_branch","pushed_at","description","archived","fork")}
        item["topics"] = topics
        if repo["fork"] or repo["archived"] or not repo["pushed_at"]:
            item["candidate"] = "Review"
        elif AI.intersection(topics):
            item["candidate"] = "Projects + AI Lab"
        else:
            item["candidate"] = "Projects"
        result[key] = item
    changes = []
    for key, item in result.items():
        if item != previous.get(key):
            changes.append(("Updated" if key in previous else "New", item))
    for key in previous.keys() - result.keys():
        changes.append(("No longer listed", previous[key]))
    return result, changes

def main():
    owner = os.environ["GITHUB_REPOSITORY_OWNER"]
    pages = json.loads(subprocess.check_output([
        "gh","api","--paginate","--slurp",
        f"users/{owner}/repos?type=owner&per_page=100&sort=full_name"]))
    old = Path("previous/inventory.json")
    previous = json.loads(old.read_text()) if old.exists() else {}
    current, changes = scan([r for page in pages for r in page], previous, owner)
    Path("inventory.json").write_text(json.dumps(current, indent=2))
    Path("changes.json").write_text(json.dumps(changes, indent=2))
    with open(os.environ["GITHUB_STEP_SUMMARY"],"a") as report:
        print(f"## {len(current)} public repositories", file=report)
        if not old.exists():
            print("Baseline inventory. All entries are new to this scan.", file=report)
        if not changes:
            print("No changes detected.",file=report)
        for status, item in changes:
            print(f"- {status} · {item['full_name']} · {item['candidate']}",file=report)

if __name__ == "__main__":
    main()
