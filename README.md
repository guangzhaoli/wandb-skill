# wandb-weave

A Claude Code skill for querying Weights & Biases experiment data and Weave LLM traces.

## Features

| Script | Description |
|--------|-------------|
| `query_runs.py` | Query W&B experiment runs, metrics, and configurations |
| `query_traces.py` | Query Weave LLM traces with filtering and pagination |
| `list_projects.py` | List available entities and projects |
| `create_report.py` | Create W&B reports programmatically |

## Installation

### As a Claude Code Skill

```bash
# Copy to Claude Code skills directory
cp -r wandb-weave ~/.claude/skills/
```

### Dependencies

```bash
pip install wandb weave
export WANDB_API_KEY="your-api-key"
```

## Usage

### Query Experiment Runs

```bash
# List recent runs
python scripts/query_runs.py <entity> <project> --limit 10

# Filter by state
python scripts/query_runs.py my-team my-project --state finished

# Sort by metric
python scripts/query_runs.py my-team my-project --sort "-summary_metrics.accuracy"
```

### Query LLM Traces

```bash
# List recent traces
python scripts/query_traces.py <entity> <project> --limit 50

# Filter by status
python scripts/query_traces.py my-team my-project --status success

# Filter by model
python scripts/query_traces.py my-team my-project --model gpt-4o

# Find slow traces (>5s)
python scripts/query_traces.py my-team my-project --min-latency 5000

# Count only
python scripts/query_traces.py my-team my-project --count-only
```

### List Projects

```bash
# List all entities and projects
python scripts/list_projects.py

# List projects for specific entity
python scripts/list_projects.py my-team
```

### Create Reports

```bash
# Create with inline content
python scripts/create_report.py my-team my-project "Weekly Summary" \
    --content "## Results\n\n- Accuracy: 95%"

# Create from markdown file
python scripts/create_report.py my-team my-project "Analysis" --file report.md
```

## File Structure

```
wandb-weave/
├── SKILL.md              # Skill metadata and instructions
├── scripts/
│   ├── query_runs.py     # Query W&B runs
│   ├── query_traces.py   # Query Weave traces
│   ├── list_projects.py  # List projects
│   └── create_report.py  # Create reports
└── references/
    └── weave_filters.md  # Advanced filter syntax
```

## License

MIT
