# Portfolio AI Agent

Find out which GitHub projects have changed since your last portfolio review. One GitHub Actions workflow checks all public repositories owned by the account that hosts this project. New repositories appear automatically, and you can write each README in your own style.

**Daily discovery and card drafts.** The first scan records a baseline without calling Copilot. Later scans, including manual runs, request a draft only for new or changed public projects that pass the review filter. These requests can consume Copilot credits. The workflow never publishes to your site.

## Run a scan

The workflow runs every day at 06:17 UTC (09:17 in Türkiye). To check sooner, open **Actions → Portfolio discovery → Run workflow**, keep the default branch selected, and start the run.

1. Open the completed run and read the summary.
2. Download **portfolio-inventory** from the artifacts section for the full results.
3. Open `inventory.json` for the current list or `changes.json` for the differences.

The first scan establishes a baseline. If the previous report has expired or been deleted, the next scan starts a fresh baseline. Reports are retained for up to 30 days.

## How Copilot CLI runs

GitHub Actions runs the [workflow](.github/workflows/portfolio.yml) on a temporary Ubuntu runner. No local Copilot installation is required.

1. Python compares the current public inventory with the previous successful scan. If there are no eligible changes, it skips the CLI installation and model calls.
2. For eligible changes, the runner installs Copilot CLI with `npm install -g @github/copilot`. The built-in workflow token uses the `copilot-requests: write` permission. No separate OpenAI key is required.
3. GitHub CLI (`gh api`) downloads each selected README. Python reads [AGENT.md](AGENT.md) as instructions and appends repository metadata and the first 12,000 README characters as data.
4. Python runs `copilot -p "<prompt>" -s` once per readable README. The prompt is passed directly as an argument. The CLI returns its final answer without an interactive chat.
5. Python validates the JSON, totals the scores and applies placement rules. The workflow saves the drafts as an artifact for human review.

### Verify a real response

Open the run summary and look for **Drafts updated**. A positive count means at least one new Copilot response passed validation. A green workflow alone does not establish this. **Need review** counts failed drafts, including missing READMEs that prevented a CLI request. Download the artifact to inspect the results.

For a small test, update the description of one eligible public repository after a baseline scan. Run the workflow with the full scan unchecked. Other eligible changes since the last scan will also be processed. If no repositories changed, expect zero updated drafts.

## Score the existing portfolio

For the initial review, choose **Run workflow** and enable **Score all eligible repositories once**. This can use Copilot credits for every eligible repository. Leave it unchecked for daily or manual incremental scans. Checking it again repeats the full analysis.

Copilot estimates technical depth (25), problem solved (20), originality (15), backend or AI relevance (15), documented quality (10), documentation (10) and recency (5). Python validates and totals the scores. These estimates reflect README evidence and metadata, not a code audit.

| Score | Suggested placement |
| --- | --- |
| 85–100 | Featured Projects |
| 70–84 | Projects |
| 50–69 | Review |
| 0–49 | No main portfolio placement |

AI products can enter AI Lab at any score. The `portfolio-ai` topic adds AI Lab and `portfolio-featured` forces featured placement. Either opts a review-only repository into analysis. `portfolio-hidden` takes priority and skips drafting. Public metadata still appears in the inventory.

Review up to six names in `shortlist.json`, with manual featured choices first. Check `review.json` for failures and verify the evidence in `cards.json`. All cards are pending manual approval. Reports in a public repository are not private. Nothing is published to the portfolio.

## Review Copilot drafts

Open `cards.json` in the artifact. Each entry uses the same repository ID as the inventory. [agent.py](agent.py) gives Copilot CLI the repository metadata, up to 12,000 characters of the default branch README, and the [curation rules](AGENT.md). It validates the response structure and uses the scoring rules above to suggest sections. Check the evidence before publishing. A push triggers a fresh README review even when only code changed. Code diffs are outside this version.

The workflow uses the built-in GitHub token with Copilot request permission. Your account needs Copilot CLI access. Missing READMEs and failed drafts appear in `review.json`. An older card may remain until the next repository change. Unchanged failures are not retried automatically.

## Read the discovery report (before scoring)

Each repository has a stable GitHub ID, so a rename counts as an update. The scan compares push timestamps, descriptions, topics, default branch names, and archive and fork status. A push may affect any branch. A repository that disappears from the public list is marked **No longer listed**.

| Suggested destination | What triggered it |
| --- | --- |
| Review | A fork, an archived repository, or a missing push timestamp |
| Projects + AI Lab | An AI-related topic such as `rag`, `llm`, or `machine-learning` |
| Projects | Other public repositories |

For example, adding the topic `rag` to an existing project can move it into the AI Lab candidate list on the next scan. Topics are hints. An untagged AI project can be missed, and a coding assistant alone does not establish that a product uses AI.

## Try the routing rules locally

Run these commands from the repository root with Python 3.10 or later. The examples use fixed inputs and require no network access or API key.

```sh
python3 preview.py
python3 -m unittest -v
```

[discover.py](discover.py) compares inventories. [test_agent.py](test_agent.py) checks eligibility and output validation without spending credits.

## Roadmap

- Include relevant code changes alongside README evidence.
- Preview updates to Projects and AI Lab while preserving manually planned entries.

## License

[MIT](LICENSE)
