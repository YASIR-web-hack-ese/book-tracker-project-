"""CLI entry point for Assignment 4: MCP Firecrawl Book Tracker."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from pydantic import ValidationError

from src.parser import DEFAULT_SOURCE_URL, parse_markdown_catalog
from src.storage import DEFAULT_DATA_PATH, load_catalog, save_catalog
from src.tracker import diff_catalogs, format_report


def build_parser() -> argparse.ArgumentParser:
    cli = argparse.ArgumentParser(
        prog="book-tracker",
        description="Parse Firecrawl Markdown book listings and track price changes.",
    )
    sub = cli.add_subparsers(dest="command", required=True)

    parse_cmd = sub.add_parser(
        "parse", help="Parse raw scraped Markdown into validated data/books.json."
    )
    parse_cmd.add_argument("--input", type=Path, required=True, help="Markdown input file")
    parse_cmd.add_argument(
        "--source-url",
        default=DEFAULT_SOURCE_URL,
        help="Base URL used to resolve relative book links",
    )
    parse_cmd.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_DATA_PATH,
        help="Output JSON path (default: data/books.json)",
    )

    report_cmd = sub.add_parser(
        "report", help="Print summary table of total, min/max/avg, and top 5 cheapest books."
    )
    report_cmd.add_argument(
        "--data",
        type=Path,
        default=DEFAULT_DATA_PATH,
        help="Catalog JSON path (default: data/books.json)",
    )
    report_cmd.add_argument(
        "--previous",
        type=Path,
        default=None,
        help="Optional previous snapshot JSON to diff price/catalog changes against",
    )
    return cli


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if args.command == "parse":
        if not args.input.exists():
            print(f"Error: Markdown input file not found: {args.input}")
            return 1
        try:
            previous = load_catalog(args.output)
            markdown = args.input.read_text(encoding="utf-8")
            catalog = parse_markdown_catalog(markdown, source_url=args.source_url)
            diff = diff_catalogs(previous, catalog)
            save_catalog(catalog, args.output)
        except (ValueError, ValidationError) as exc:
            print(f"Error: {exc}")
            return 1
        print(f"Saved {catalog.total_books} validated books to {args.output}")
        print(format_report(catalog, diff=diff))
        return 0

    if args.command == "report":
        try:
            catalog = load_catalog(args.data)
            if catalog is None:
                print(
                    f"Error: Catalog file not found at {args.data}. "
                    "Run `uv run python -m src.main parse --input <file.md>` first."
                )
                return 1
            previous = load_catalog(args.previous) if args.previous else None
            diff = diff_catalogs(previous, catalog) if previous is not None else None
        except (ValueError, ValidationError) as exc:
            print(f"Error: Invalid catalog data ({exc})")
            return 1
        print(format_report(catalog, diff=diff))
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
