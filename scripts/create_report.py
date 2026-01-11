#!/usr/bin/env python3
"""Create W&B reports programmatically.

Usage:
    python create_report.py <entity> <project> <title> [options]

Examples:
    # Create a simple report
    python create_report.py my-team my-project "Weekly Summary" --content "## Results\n\nGreat progress!"

    # Create from markdown file
    python create_report.py my-team my-project "Analysis Report" --file report.md

    # Create with description
    python create_report.py my-team my-project "Q4 Report" --content "..." --description "Quarterly analysis"
"""

import argparse
import json
import os
import sys

try:
    import wandb
    from wandb.apis.reports import Report, MarkdownBlock, H1, H2, P
except ImportError:
    print("Error: wandb not installed. Run: pip install wandb", file=sys.stderr)
    sys.exit(1)


def create_report(entity: str, project: str, title: str,
                  content: str, description: str = None) -> str:
    """Create a W&B report and return its URL."""
    # Initialize API
    api = wandb.Api()

    # Create report
    report = Report(
        project=project,
        entity=entity,
        title=title,
        description=description or "",
    )

    # Add markdown content as blocks
    blocks = []

    # Parse markdown and add blocks
    lines = content.split('\n')
    current_text = []

    for line in lines:
        if line.startswith('# '):
            if current_text:
                blocks.append(MarkdownBlock(text='\n'.join(current_text)))
                current_text = []
            blocks.append(H1(text=line[2:].strip()))
        elif line.startswith('## '):
            if current_text:
                blocks.append(MarkdownBlock(text='\n'.join(current_text)))
                current_text = []
            blocks.append(H2(text=line[3:].strip()))
        else:
            current_text.append(line)

    if current_text:
        blocks.append(MarkdownBlock(text='\n'.join(current_text)))

    report.blocks = blocks

    # Save report
    report.save()

    return report.url


def main():
    parser = argparse.ArgumentParser(description="Create W&B reports")
    parser.add_argument("entity", help="W&B entity/team name")
    parser.add_argument("project", help="Project name")
    parser.add_argument("title", help="Report title")
    parser.add_argument("--content", type=str, help="Markdown content")
    parser.add_argument("--file", type=str, help="Read content from file")
    parser.add_argument("--description", type=str, help="Report description")

    args = parser.parse_args()

    # Check API key
    if not os.environ.get("WANDB_API_KEY"):
        print("Error: WANDB_API_KEY environment variable not set", file=sys.stderr)
        sys.exit(1)

    # Get content
    if args.file:
        if not os.path.exists(args.file):
            print(f"Error: File not found: {args.file}", file=sys.stderr)
            sys.exit(1)
        with open(args.file, 'r') as f:
            content = f.read()
    elif args.content:
        content = args.content.replace('\\n', '\n')
    else:
        print("Error: Either --content or --file must be provided", file=sys.stderr)
        sys.exit(1)

    # Create report
    url = create_report(
        entity=args.entity,
        project=args.project,
        title=args.title,
        content=content,
        description=args.description
    )

    print(json.dumps({
        "success": True,
        "url": url,
        "title": args.title
    }, indent=2))


if __name__ == "__main__":
    main()
