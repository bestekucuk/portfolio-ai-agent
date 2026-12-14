# Portfolio AI Agent

Find out which GitHub projects have changed since your last portfolio review. One GitHub Actions workflow checks all public repositories owned by the account that hosts this project. New repositories appear automatically, and you can write each README in your own style.

**Current stage — repository discovery.** The workflow suggests where projects might belong and produces a report. It does not call Copilot, spend AI credits, or publish changes to your website.

## Run a scan

The workflow runs every Monday at 06:17 UTC (09:17 in Türkiye). To check sooner, open **Actions → Portfolio discovery → Run workflow**, keep the default branch selected, and start the run.

1. Open the completed run and read the summary.
2. Download **portfolio-inventory** from the artifacts section for the full results.
3. Open `inventory.json` for the current list or `changes.json` for the differences.

The first scan establishes a baseline. If the previous report has expired or been deleted, the next scan starts a fresh baseline. Reports are retained for up to 30 days.

## Read the report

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

[discover.py](discover.py) builds the inventory. [preview.py](preview.py) demonstrates how a future AI classification would map to portfolio sections. The two steps are currently independent.

## Roadmap

- Give Copilot CLI the [curation rules](AGENT.md) and relevant documentation from changed repositories.
- Validate each proposed card against the source material and separate shipped features from planned work.
- Preview updates to Projects and AI Lab while preserving manually planned entries.

## License

[MIT](LICENSE)
