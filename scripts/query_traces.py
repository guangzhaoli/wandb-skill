#!/usr/bin/env python3
"""Query Weave LLM traces with filtering and pagination.

Usage:
    python query_traces.py <entity> <project> [options]

Examples:
    # List recent traces
    python query_traces.py my-team my-project --limit 50

    # Filter by status
    python query_traces.py my-team my-project --status success

    # Filter by model
    python query_traces.py my-team my-project --model gpt-4o

    # Find slow traces (>5 seconds)
    python query_traces.py my-team my-project --min-latency 5000

    # Count only (no data)
    python query_traces.py my-team my-project --count-only
"""

import argparse
import json
import os
import sys

try:
    import weave
    from weave.trace_server import trace_server_interface as tsi
except ImportError:
    print("Error: weave not installed. Run: pip install weave", file=sys.stderr)
    sys.exit(1)


def build_filter(status: str = None, model: str = None,
                 min_latency: int = None, roots_only: bool = False) -> dict:
    """Build a Weave filter dict from simple parameters."""
    conditions = []

    if status:
        conditions.append({
            "$eq": [{"$getField": "status"}, {"$literal": status}]
        })

    if model:
        conditions.append({
            "$eq": [{"$getField": "attributes.model"}, {"$literal": model}]
        })

    if min_latency:
        conditions.append({
            "$gt": [{"$getField": "latency_ms"}, {"$literal": min_latency}]
        })

    filter_dict = {}

    if roots_only:
        filter_dict["trace_roots_only"] = True

    if conditions:
        if len(conditions) == 1:
            filter_dict["$expr"] = conditions[0]
        else:
            filter_dict["$expr"] = {"$and": conditions}

    return filter_dict if filter_dict else None


def query_traces(entity: str, project: str, limit: int = 50,
                 filters: dict = None, sort_by: str = None) -> list:
    """Query Weave traces."""
    # Initialize Weave client
    client = weave.init(f"{entity}/{project}")

    # Get calls (traces)
    calls = client.get_calls(
        filter=filters,
        limit=limit,
        sort_by=sort_by or [{"field": "started_at", "direction": "desc"}]
    )

    results = []
    for call in calls:
        results.append({
            "id": call.id,
            "op_name": call.op_name,
            "status": call.status,
            "started_at": str(call.started_at) if call.started_at else None,
            "ended_at": str(call.ended_at) if call.ended_at else None,
            "latency_ms": call.latency_ms if hasattr(call, 'latency_ms') else None,
            "inputs": call.inputs if hasattr(call, 'inputs') else None,
            "output": call.output if hasattr(call, 'output') else None,
            "attributes": call.attributes if hasattr(call, 'attributes') else {},
        })

    return results


def count_traces(entity: str, project: str, filters: dict = None) -> int:
    """Count Weave traces without returning data."""
    client = weave.init(f"{entity}/{project}")

    # Get count
    count = client.get_calls_count(filter=filters)
    return count


def main():
    parser = argparse.ArgumentParser(description="Query Weave LLM traces")
    parser.add_argument("entity", help="W&B entity/team name")
    parser.add_argument("project", help="Project name")
    parser.add_argument("--limit", type=int, default=50, help="Max results (default: 50)")
    parser.add_argument("--status", choices=["success", "error", "running"],
                        help="Filter by trace status")
    parser.add_argument("--model", type=str, help="Filter by model name")
    parser.add_argument("--min-latency", type=int, help="Min latency in ms")
    parser.add_argument("--roots-only", action="store_true",
                        help="Only return root traces")
    parser.add_argument("--count-only", action="store_true",
                        help="Only return count, not data")
    parser.add_argument("--filter", type=str,
                        help="Custom JSON filter (advanced)")

    args = parser.parse_args()

    # Check API key
    if not os.environ.get("WANDB_API_KEY"):
        print("Error: WANDB_API_KEY environment variable not set", file=sys.stderr)
        sys.exit(1)

    # Build or parse filter
    if args.filter:
        try:
            filters = json.loads(args.filter)
        except json.JSONDecodeError as e:
            print(f"Error: Invalid JSON filter: {e}", file=sys.stderr)
            sys.exit(1)
    else:
        filters = build_filter(
            status=args.status,
            model=args.model,
            min_latency=args.min_latency,
            roots_only=args.roots_only
        )

    # Query or count
    if args.count_only:
        count = count_traces(args.entity, args.project, filters)
        print(json.dumps({"count": count}))
    else:
        traces = query_traces(
            entity=args.entity,
            project=args.project,
            limit=args.limit,
            filters=filters
        )
        print(json.dumps(traces, indent=2, default=str))


if __name__ == "__main__":
    main()
