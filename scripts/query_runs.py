#!/usr/bin/env python3
"""Query W&B experiment runs, metrics, and configurations.

Usage:
    python query_runs.py <entity> <project> [options]

Examples:
    # List recent runs
    python query_runs.py my-team my-project --limit 10

    # Filter by state
    python query_runs.py my-team my-project --state finished

    # Sort by metric
    python query_runs.py my-team my-project --sort "-summary_metrics.accuracy"

    # Filter by config
    python query_runs.py my-team my-project --filter '{"config.model": "gpt-4"}'
"""

import argparse
import json
import os
import sys

try:
    import wandb
except ImportError:
    print("Error: wandb not installed. Run: pip install wandb", file=sys.stderr)
    sys.exit(1)


def query_runs(entity: str, project: str, limit: int = 20, state: str = None,
               sort: str = "-created_at", filters: dict = None) -> list:
    """Query W&B runs with filtering and sorting."""
    api = wandb.Api()

    # Build filters
    filter_dict = filters or {}
    if state:
        filter_dict["state"] = state

    # Query runs
    runs = api.runs(
        path=f"{entity}/{project}",
        filters=filter_dict,
        order=sort,
        per_page=limit
    )

    results = []
    for run in runs:
        results.append({
            "id": run.id,
            "name": run.name,
            "state": run.state,
            "created_at": str(run.created_at),
            "config": dict(run.config),
            "summary": dict(run.summary) if run.summary else {},
            "tags": run.tags,
            "notes": run.notes,
            "url": run.url
        })
        if len(results) >= limit:
            break

    return results


def main():
    parser = argparse.ArgumentParser(description="Query W&B experiment runs")
    parser.add_argument("entity", help="W&B entity/team name")
    parser.add_argument("project", help="Project name")
    parser.add_argument("--limit", type=int, default=20, help="Max results (default: 20)")
    parser.add_argument("--state", choices=["running", "finished", "crashed", "failed"],
                        help="Filter by run state")
    parser.add_argument("--sort", default="-created_at",
                        help="Sort order (default: -created_at)")
    parser.add_argument("--filter", type=str, help="JSON filter dict")
    parser.add_argument("--output", choices=["json", "table"], default="json",
                        help="Output format (default: json)")

    args = parser.parse_args()

    # Check API key
    if not os.environ.get("WANDB_API_KEY"):
        print("Error: WANDB_API_KEY environment variable not set", file=sys.stderr)
        sys.exit(1)

    # Parse filter
    filters = None
    if args.filter:
        try:
            filters = json.loads(args.filter)
        except json.JSONDecodeError as e:
            print(f"Error: Invalid JSON filter: {e}", file=sys.stderr)
            sys.exit(1)

    # Query runs
    runs = query_runs(
        entity=args.entity,
        project=args.project,
        limit=args.limit,
        state=args.state,
        sort=args.sort,
        filters=filters
    )

    # Output results
    if args.output == "json":
        print(json.dumps(runs, indent=2, default=str))
    else:
        # Table format
        if not runs:
            print("No runs found.")
            return
        print(f"{'Name':<30} {'State':<10} {'Created':<20}")
        print("-" * 60)
        for run in runs:
            print(f"{run['name']:<30} {run['state']:<10} {run['created_at'][:19]:<20}")


if __name__ == "__main__":
    main()
