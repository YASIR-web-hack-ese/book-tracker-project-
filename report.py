"""Pure calculation and reporting utilities for book-tracker."""

from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

DEFAULT_BOOKS_PATH = Path(__file__).resolve().parent / "books.json"


def total_books(books: list[dict[str, Any]]) -> int:
    return len(books)


def average_price(books: list[dict[str, Any]]) -> float:
    if not books:
        return 0.0
    return sum(float(book["price"]) for book in books) / len(books)


def cheapest_book(books: list[dict[str, Any]]) -> dict[str, Any] | None:
    if not books:
        return None
    return min(books, key=lambda book: float(book["price"]))


def five_star_count(books: list[dict[str, Any]]) -> int:
    return sum(1 for book in books if int(book["rating"]) == 5)


def category_summary(
    books: list[dict[str, Any]],
) -> dict[str, dict[str, int | float]]:
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for book in books:
        grouped[str(book["category"])].append(book)

    summary: dict[str, dict[str, int | float]] = {}
    for category, items in grouped.items():
        summary[category] = {
            "count": len(items),
            "average_price": average_price(items),
        }
    return summary


def format_report(books: list[dict[str, Any]]) -> str:
    total = total_books(books)
    avg = average_price(books)
    cheapest = cheapest_book(books)
    five_stars = five_star_count(books)
    categories = category_summary(books)

    lines = [
        "Book Tracker Report",
        "===================",
        f"Total books: {total}",
        f"Average price: £{avg:.2f}",
    ]
    if cheapest is not None:
        lines.append(
            f"Cheapest book: {cheapest['title']} (£{float(cheapest['price']):.2f})"
        )
    else:
        lines.append("Cheapest book: None")
    lines.append(f"5-star books: {five_stars}")
    lines.append("")
    lines.append("By category:")
    for category, stats in categories.items():
        lines.append(
            f"- {category}: {stats['count']} books "
            f"(avg £{float(stats['average_price']):.2f})"
        )
    return "\n".join(lines)


def load_books(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        raise FileNotFoundError(
            f"Missing data file: {path}. "
            "Restore or regenerate books.json with Travel, Mystery, and "
            "Science records before running report.py."
        )

    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(
            f"Invalid JSON in {path} (line {exc.lineno}, column {exc.colno}). "
            "Fix the JSON syntax or regenerate books.json and re-run report.py."
        ) from exc

    if not isinstance(data, list):
        raise ValueError(
            f"Expected a JSON array of book objects in {path}. "
            "Regenerate books.json and re-run report.py."
        )

    return data


def main(books_path: Path = DEFAULT_BOOKS_PATH) -> int:
    try:
        books = load_books(books_path)
    except (FileNotFoundError, ValueError) as exc:
        print(f"Error: {exc}")
        return 1

    if not books:
        print(
            f"Error: {books_path} contains no books. "
            "Add book records or regenerate books.json and re-run report.py."
        )
        return 1

    print(format_report(books))
    return 0


if __name__ == "__main__":
    sys.exit(main())
