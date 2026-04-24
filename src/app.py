#!/usr/bin/env python3
"""
Karpathy Knowledge Base - Main Entry Point

命令行接口（CLI）for the personal knowledge base system.
"""

import argparse
import sys
from pathlib import Path

# Support running as script (python src/app.py) or module (python -m src.app)
try:
    from .ingest import Ingestor
    from .config import Config
    from .query_engine import KarpathyKnowledgeBase
    from .linter import run_lint
except ImportError:
    from ingest import Ingestor
    from config import Config
    from query_engine import KarpathyKnowledgeBase
    from linter import run_lint


def cmd_ingest(args):
    """Ingest command: Process documents from raw/ to wiki/"""

    config = Config()
    ingestor = Ingestor(config)

    if args.files:
        for filepath in args.files:
            result = ingestor.ingest_file(Path(filepath), force=args.force)
            print(f"[{result['status']}] {result.get('message', '')}")
    else:
        # 扫描 raw/ 目录下未处理的文章
        print("Scanning raw/ directory for unprocessed files...")
        papers = list(config.papers_dir.glob("*.md"))
        notes = list(config.notes_dir.glob("*.md"))
        webclips = list(config.webclips_dir.glob("*.md"))

        all_files = papers + notes + webclips
        if not all_files:
            print("No files found in raw/")
            return

        for filepath in all_files:
            result = ingestor.ingest_file(filepath)
            print(f"[{result['status']}] {result.get('message', '')}")


def cmd_query(args):
    """Query command: Ask questions to the knowledge base"""

    config = Config()
    kb = KarpathyKnowledgeBase(config=config)

    if args.reflect:
        output_path = f"outputs/reflect-{args.reflect.replace(' ', '-')}.md"
        response = kb.reflect(args.reflect, output_path=output_path)
        print("\n" + "="*50)
        print(f"REFLECT: {args.reflect}")
        print("="*50)
        print(response)
    elif args.query:
        response = kb.query(args.query, mode=args.mode)
        print("\n" + "="*50)
        print(f"Q: {args.query}")
        print("="*50)
        print(response)
    else:
        print("Please provide a query or use --reflect for analysis")


def cmd_lint(args):
    """Lint command: Run health checks on the knowledge base"""
    run_lint()


def cmd_status(args):
    """Status command: Show knowledge base statistics"""

    config = Config()

    print("=== Knowledge Base Status ===\n")

    # Count files
    papers = len(list(config.papers_dir.glob("*.md")))
    notes = len(list(config.notes_dir.glob("*.md")))
    webclips = len(list(config.webclips_dir.glob("*.md")))

    sources = len(list(config.sources_dir.glob("*.md")))
    concepts = len(list(config.concepts_dir.glob("*.md")))
    entities = len(list(config.entities_dir.glob("*.md")))
    synthesis = len(list(config.synthesis_dir.glob("*.md")))

    print("Raw (Input Layer):")
    print(f"  Papers:     {papers}")
    print(f"  Notes:      {notes}")
    print(f"  Webclips:   {webclips}")
    print(f"\nWiki (Knowledge Layer):")
    print(f"  Sources:    {sources}")
    print(f"  Concepts:   {concepts}")
    print(f"  Entities:   {entities}")
    print(f"  Synthesis:  {synthesis}")
    print(f"\nConfig:")
    print(f"  LLM Provider: {config.llm_provider}")
    print(f"  Query Mode:   {config.default_query_mode}")


def main():
    parser = argparse.ArgumentParser(
        prog="karpathy-kb",
        description="Personal Knowledge Base - Inspired by Karpathy's LLM Wiki"
    )

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # Ingest command
    ingest_parser = subparsers.add_parser("ingest", help="Ingest documents from raw/ to wiki/")
    ingest_parser.add_argument("files", nargs="*", help="Files to ingest")
    ingest_parser.add_argument("--force", action="store_true", help="Force re-ingest")
    ingest_parser.set_defaults(func=cmd_ingest)

    # Query command
    query_parser = subparsers.add_parser("query", help="Query the knowledge base")
    query_parser.add_argument("query", nargs="?", help="Query question")
    query_parser.add_argument("--mode", choices=["hybrid", "full", "qmd"], default="hybrid")
    query_parser.add_argument("--reflect", help="REFLECT mode: analyze a topic")
    query_parser.set_defaults(func=cmd_query)

    # Lint command
    lint_parser = subparsers.add_parser("lint", help="Run health checks")
    lint_parser.set_defaults(func=cmd_lint)

    # Status command
    status_parser = subparsers.add_parser("status", help="Show knowledge base status")
    status_parser.set_defaults(func=cmd_status)

    args = parser.parse_args()

    if args.command is None:
        parser.print_help()
        sys.exit(1)

    args.func(args)


if __name__ == "__main__":
    main()
