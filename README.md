# wandb-skill

A Claude Code skill for Weights & Biases and Weave.

## Installation

```bash
git clone https://github.com/guangzhaoli/wandb-skill.git
cp -r wandb-skill ~/.claude/skills/wandb-weave
```

## Prerequisites

```bash
pip install wandb weave
export WANDB_API_KEY="your-api-key"
```

## How It Works

This skill automatically triggers when you mention:

- "查询 W&B 实验" / "query wandb runs"
- "分析 Weave traces" / "analyze traces"
- "列出项目" / "list projects"
- "创建报告" / "create report"

Claude will use the appropriate script to fulfill your request.

## Scripts

| Script | Purpose |
|--------|---------|
| **query_runs.py** | Query experiment runs with filtering by state, sorting by metrics |
| **query_traces.py** | Analyze LLM traces - filter by status, model, latency |
| **list_projects.py** | List all accessible entities and projects |
| **create_report.py** | Generate shareable W&B reports from markdown |

## Example Prompts

- "帮我查询 my-team/my-project 里最近完成的 10 个 runs"
- "分析一下 traces 里有多少错误"
- "找出延迟超过 5 秒的 LLM 调用"
- "创建一个本周训练总结报告"

## License

MIT
