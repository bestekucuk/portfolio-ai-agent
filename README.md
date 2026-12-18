# Portfolio AI Agent

![Public READMEs to Reviewed cards](docs/project-cover.svg)

![Python](https://img.shields.io/badge/Python-e1d5f5?style=flat) ![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-e1d5f5?style=flat) ![Copilot CLI](https://img.shields.io/badge/Copilot_CLI-e1d5f5?style=flat)

A repository README explains how to run a project. A portfolio visitor wants to know what it does and why it matters. This agent drafts a shorter version from public evidence and keeps publication under manual control.

[Live portfolio](https://bestekucuk.dev/) · [Published cards](feed.json) · [Curation rules](AGENT.md) · [Actions](https://github.com/bestekucuk/portfolio-ai-agent/actions)

## Quick start

From the repository root with Python 3.10 or newer, preview the routing decisions and run the tests locally.

```sh
python3 preview.py
python3 -m unittest -v
```

For one real model call, open **Actions → Live Copilot draft → Run workflow** on the default branch. This uses Copilot credits and validates one pending draft without changing the published feed.

## Design decisions

| Decision | Why it matters |
| --- | --- |
| Keep [scoring rules](AGENT.md) separate from [validation](agent.py) | Python checks the response and computes the destinations. |
| Store drafts as workflow artifacts | A reviewer can select a specific run before publishing. |
| Keep [publication](publish.py) separate from discovery | A failed refresh can drop a stale draft without removing a live card. |

**Discovery runs daily. Publishing is my decision.** A green scan means the workflow finished. To see whether Copilot wrote anything, read **Drafts updated** in the run summary. To see what visitors can read, open [feed.json](feed.json).

## Follow one project

Suppose I add a feature to a public project and explain it in its README. The next scan notices a push. Copilot drafts a card, Python checks it, and I review it before it reaches the site. The first Portfolio AI Agent card was written by hand to connect and test the page.

```mermaid
flowchart TD
    A[Daily or manual scan] --> B{Eligible change?}
    B -->|No| C[Save inventory and stop]
    B -->|Yes| D[Copilot reads README and AGENT.md]
    D --> E{Python validates card}
    E -->|Failed| F[review.json]
    E -->|Passed| G[cards.json in Actions artifact]
    G --> H{Approve this version?}
    H -->|Wait| I[Keep current site]
    H -->|Publish reviewed card| J[feed.json on main]
    J --> K[Projects]
    J --> L[AI Lab]
```

## My morning checklist

1. Open [Portfolio discovery](https://github.com/bestekucuk/portfolio-ai-agent/actions/workflows/portfolio.yml). Choose a successful run. For a fresh check, click **Run workflow** and leave the full scan box unchecked.
2. Download **portfolio-inventory** under **Artifacts** and unzip it. Find the repository name in `inventory.json`. Use its numeric key to find the draft in `cards.json`. Check its description, evidence, stack, walkthrough and sections. If the name appears in `review.json`, fix the source and scan again.
3. Copy the number after `/actions/runs/` in that run's URL. This identifies the exact snapshot you reviewed. Artifacts expire after 30 days.
4. Open [Publish reviewed card](https://github.com/bestekucuk/portfolio-ai-agent/actions/workflows/publish.yml) → **Run workflow** on **main**. Enter the exact repository name, for example `portfolio-ai-agent`, and the run number from step 3. Choose **publish**. Publish one card at a time, waiting for each run to finish.
5. Check [the public feed](feed.json), then reopen the site. GitHub may cache the previous version for a few minutes. Only the suggested public sections receive the card. Neither scores nor evidence are exported.

**Want to wait?** Do nothing. Drafts stay pending in their original snapshots. The feed is the record of published cards. Publishing an older snapshot can replace newer text.

**Want to remove a card?** Choose **remove** with its exact repository name and leave the run number blank. Do this when retiring, hiding, renaming or making a project private. Discovery does not retract previous publications. Removing a feed entry leaves the site’s hand-written projects intact. The site keeps a bundled copy of the first agent card for network failures.

**Want to check the connection?** Run [Check live portfolio](https://github.com/bestekucuk/portfolio-ai-agent/actions/workflows/check-site.yml). It expects the original agent card and four steps. It checks the live feed, desktop and mobile interaction, the old `/portfolio/` redirect and fallback without asking Copilot for a draft.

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

Review up to six names in `shortlist.json`, with manual featured choices first. Check `review.json` for failures and verify the evidence in `cards.json`. All cards are pending manual approval. Reports in a public repository are not private. Discovery alone leaves the live feed unchanged.

## Review Copilot drafts

Open `cards.json` in the artifact. Each entry uses the same repository ID as the inventory. [agent.py](agent.py) gives Copilot CLI the repository metadata, up to 12,000 characters of the default branch README, and the [curation rules](AGENT.md). It validates the response structure and uses the scoring rules above to suggest sections. Check the evidence before publishing. A push triggers a fresh README review even when only code changed. Code diffs are outside this version.

The workflow uses the built-in GitHub token with Copilot request permission. Your account needs Copilot CLI access. Missing READMEs and failed drafts appear in `review.json`. A failed refresh drops the outdated draft from the new snapshot. Published cards stay live. After changing AGENT.md, run a full scan to refresh unchanged repositories. Unchanged failures are not retried automatically.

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
- Preview a side-by-side comparison before approval.

## License

[MIT](LICENSE)
