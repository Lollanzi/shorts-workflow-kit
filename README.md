# Shorts Workflow Kit

A small, local-first toolkit for independent creators who produce short-form videos with AI-assisted workflows.

It helps you:
- keep video ideas and production status in a simple JSON library;
- generate a Markdown production brief for each Short;
- summarize performance data from a YouTube Studio CSV export.

No API keys, cloud account, or third-party Python packages are required.

## Requirements

- Python 3.10+

## Quick start

```bash
python -m shorts_workflow --help
```

If running from the repository root, install in editable mode:

```bash
python -m pip install -e .
shorts-workflow --help
```

## Examples

Create a new idea:

```bash
shorts-workflow add --title "The Hidden Lighthouse" --hook "A tiny lighthouse reveals a secret" --format "9:16" --duration 30
```

List your ideas:

```bash
shorts-workflow list
```

Generate a production brief:

```bash
shorts-workflow brief 1 --output lighthouse-brief.md
```

Update a video's status:

```bash
shorts-workflow status 1 --status published
```

Analyze a CSV exported from YouTube Studio:

```bash
shorts-workflow report examples/youtube_sample.csv
```

The CSV report recognizes common column names such as `Video title`, `Views`, `Likes`, and `Comments` (case-insensitive). Unknown or missing columns are handled gracefully.

## Data and privacy

Your content library is stored locally in `shorts_workflow_data.json` in the current directory. The tool does not upload data anywhere. Keep that file private if it contains unpublished ideas.

## Project status

This is an initial, practical open-source release. It is not affiliated with YouTube or Anthropic. Contributions, bug reports, and feature requests are welcome.

## License

MIT. See [LICENSE](LICENSE).
