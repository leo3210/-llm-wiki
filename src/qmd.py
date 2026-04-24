#!/usr/bin/env python3
"""
qmd - Knowledge Base Index Manager

A simple tool to manage the knowledge base index.
Commands: add, status, query, multi-get
"""

import sys
import os
import json
import re
from pathlib import Path
from datetime import datetime

BASE_DIR = Path.cwd()
INDEX_FILE = BASE_DIR / ".qmd" / "index.json"


def get_all_md_files(directory: Path) -> list:
    """Get all markdown files in directory."""
    files = []
    for root, _, filenames in os.walk(directory):
        # Skip templates and outputs
        if "templates" in root or "outputs" in root:
            continue
        for f in filenames:
            if f.endswith(".md"):
                filepath = Path(root) / f
                files.append(str(filepath.relative_to(BASE_DIR)))
    return files


def cmd_add(directory: str):
    """Add directory to index."""
    dir_path = BASE_DIR / directory
    if not dir_path.exists():
        print(f"Error: Directory {directory} does not exist")
        sys.exit(1)

    files = get_all_md_files(dir_path)
    index = {
        "created": datetime.now().isoformat(),
        "updated": datetime.now().isoformat(),
        "files": files
    }

    (BASE_DIR / ".qmd").mkdir(exist_ok=True)
    with open(INDEX_FILE, "w") as f:
        json.dump(index, f, indent=2)

    print(f"Added {len(files)} files to index")


def cmd_status():
    """Show index status."""
    if not INDEX_FILE.exists():
        print("No index found. Run 'qmd add wiki/' first.")
        sys.exit(1)

    with open(INDEX_FILE, "r") as f:
        index = json.load(f)

    print(f"Index created: {index['created']}")
    print(f"Last updated: {index['updated']}")
    print(f"Total files: {len(index['files'])}")
    print("\nFiles:")
    for f in index['files']:
        print(f"  - {f}")


def cmd_query(query: str, as_json: bool = False):
    """Simple query against index."""
    if not INDEX_FILE.exists():
        print("No index found.")
        sys.exit(1)

    with open(INDEX_FILE, "r") as f:
        index = json.load(f)

    # Simple keyword match
    results = []
    query_lower = query.lower()
    for filepath in index['files']:
        full_path = BASE_DIR / filepath
        if full_path.exists():
            content = full_path.read_text(encoding='utf-8')
            if query_lower in content.lower():
                results.append(filepath)

    if as_json:
        print(json.dumps({"results": results[:5]}))
    else:
        print(f"Found {len(results)} results for '{query}':")
        for r in results[:5]:
            print(f"  - {r}")


def cmd_multi_get(pattern: str, limit: int = 20):
    """Get multiple files by pattern."""
    if not INDEX_FILE.exists():
        print("No index found.")
        sys.exit(1)

    with open(INDEX_FILE, "r") as f:
        index = json.load(f)

    # Simple glob pattern
    pattern_re = pattern.replace("*", ".*")
    results = [f for f in index['files'] if re.match(pattern_re, f)]

    for filepath in results[:limit]:
        full_path = BASE_DIR / filepath
        if full_path.exists():
            print(f"\n=== {filepath} ===")
            print(full_path.read_text()[:500])


def main():
    if len(sys.argv) < 2:
        print("Usage: qmd <command> [args]")
        print("Commands: add, status, query, multi-get")
        sys.exit(1)

    cmd = sys.argv[1]

    if cmd == "add":
        if len(sys.argv) < 3:
            print("Usage: qmd add <directory>")
            sys.exit(1)
        cmd_add(sys.argv[2])
    elif cmd == "status":
        cmd_status()
    elif cmd == "query":
        if len(sys.argv) < 3:
            print("Usage: qmd query <query>")
            sys.exit(1)
        as_json = "--json" in sys.argv
        cmd_query(sys.argv[2], as_json)
    elif cmd == "multi-get":
        if len(sys.argv) < 3:
            print("Usage: qmd multi-get <pattern>")
            sys.exit(1)
        limit = 20
        if "-l" in sys.argv:
            idx = sys.argv.index("-l")
            limit = int(sys.argv[idx + 1])
        cmd_multi_get(sys.argv[2], limit)
    else:
        print(f"Unknown command: {cmd}")
        sys.exit(1)


if __name__ == "__main__":
    main()
