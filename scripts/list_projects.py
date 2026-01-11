#!/usr/bin/env python3
"""List W&B entities and projects.

Usage:
    python list_projects.py [entity]

Examples:
    # List all entities and their projects
    python list_projects.py

    # List projects for a specific entity
    python list_projects.py my-team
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


def list_entities() -> list:
    """List all accessible entities."""
    api = wandb.Api()

    # Get user's default entity
    viewer = api.viewer

    entities = []

    # Add user entity
    entities.append({
        "name": viewer.entity,
        "type": "user"
    })

    # Add team entities
    for team in viewer.teams:
        entities.append({
            "name": team.name,
            "type": "team"
        })

    return entities


def list_projects(entity: str) -> list:
    """List projects for an entity."""
    api = wandb.Api()

    projects = api.projects(entity=entity)

    results = []
    for project in projects:
        results.append({
            "name": project.name,
            "entity": project.entity,
            "description": project.description,
            "created_at": str(project.created_at) if hasattr(project, 'created_at') else None,
            "url": f"https://wandb.ai/{project.entity}/{project.name}"
        })

    return results


def main():
    parser = argparse.ArgumentParser(description="List W&B entities and projects")
    parser.add_argument("entity", nargs="?", help="Entity name (optional)")
    parser.add_argument("--entities-only", action="store_true",
                        help="Only list entities, not projects")

    args = parser.parse_args()

    # Check API key
    if not os.environ.get("WANDB_API_KEY"):
        print("Error: WANDB_API_KEY environment variable not set", file=sys.stderr)
        sys.exit(1)

    if args.entities_only:
        # Just list entities
        entities = list_entities()
        print(json.dumps(entities, indent=2))
        return

    if args.entity:
        # List projects for specific entity
        projects = list_projects(args.entity)
        print(json.dumps(projects, indent=2, default=str))
    else:
        # List all entities and their projects
        entities = list_entities()
        result = []

        for entity in entities:
            projects = list_projects(entity["name"])
            result.append({
                "entity": entity["name"],
                "type": entity["type"],
                "projects": projects
            })

        print(json.dumps(result, indent=2, default=str))


if __name__ == "__main__":
    main()
