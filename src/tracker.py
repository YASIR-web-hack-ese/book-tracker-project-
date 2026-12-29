"""Price statistics, snapshot diffing, and summary formatting."""

from __future__ import annotations

from pydantic import BaseModel

from src.models import Book, BookCatalog


class PriceChange(BaseModel):
    title: str
    url: str
    old_price_gbp: float
    new_price_gbp: float
    delta_gbp: float


class PriceStats(BaseModel):
    total_books: int
    min_price_gbp: float
    max_price_gbp: float
    avg_price_gbp: float
    cheapest_books: list[Book]


class CatalogDiff(BaseModel):
    added: list[Book]
    removed: list[Book]
    price_changes: list[PriceChange]
    stats: PriceStats


def compute_stats(catalog: BookCatalog, top_n: int = 5) -> PriceStats:
    if not catalog.books:
        return PriceStats(
            total_books=0,
            min_price_gbp=0.0,
            max_price_gbp=0.0,
            avg_price_gbp=0.0,
            cheapest_books=[],
        )

    prices = [b.price_gbp for b in catalog.books]
    cheapest = sorted(catalog.books, key=lambda b: (b.price_gbp, b.title))[:top_n]
    return PriceStats(
        total_books=len(catalog.books),
        min_price_gbp=round(min(prices), 2),
        max_price_gbp=round(max(prices), 2),
        avg_price_gbp=round(sum(prices) / len(prices), 2),
        cheapest_books=cheapest,
    )


def diff_catalogs(previous: BookCatalog | None, current: BookCatalog) -> CatalogDiff:
    stats = compute_stats(current)
    if previous is None:
        return CatalogDiff(
            added=list(current.books),
            removed=[],
            price_changes=[],
            stats=stats,
        )

    prev_by_url = {str(b.url): b for b in previous.books}
    curr_by_url = {str(b.url): b for b in current.books}

    added = [b for u, b in curr_by_url.items() if u not in prev_by_url]
    removed = [b for u, b in prev_by_url.items() if u not in curr_by_url]

    price_changes: list[PriceChange] = []
    for u, curr_book in curr_by_url.items():
        prev_book = prev_by_url.get(u)
        if prev_book is None:
            continue
        if round(prev_book.price_gbp, 2) != round(curr_book.price_gbp, 2):
            delta = round(curr_book.price_gbp - prev_book.price_gbp, 2)
            price_changes.append(
                PriceChange(
                    title=curr_book.title,
                    url=u,
                    old_price_gbp=prev_book.price_gbp,
                    new_price_gbp=curr_book.price_gbp,
                    delta_gbp=delta,
                )
            )

    return CatalogDiff(
        added=added,
        removed=removed,
        price_changes=price_changes,
        stats=stats,
    )


def format_report(catalog: BookCatalog, diff: CatalogDiff | None = None) -> str:
    stats = diff.stats if diff is not None else compute_stats(catalog)
    lines = [
        "MCP Firecrawl Book Tracker Report",
        "=================================",
        f"Source: {catalog.source_url}",
        f"Total books: {stats.total_books}",
        f"Average price: £{stats.avg_price_gbp:.2f}",
        f"Min price: £{stats.min_price_gbp:.2f}",
        f"Max price: £{stats.max_price_gbp:.2f}",
        "",
        "Top 5 cheapest books:",
    ]
    for book in stats.cheapest_books:
        lines.append(
            f"- {book.title} — £{book.price_gbp:.2f} "
            f"({book.rating}/5, {book.availability})"
        )

    if diff is not None:
        lines.append("")
        lines.append(
            f"Changes: +{len(diff.added)} added, -{len(diff.removed)} removed, "
            f"{len(diff.price_changes)} price changes"
        )
        for ch in diff.price_changes:
            sign = "+" if ch.delta_gbp > 0 else ""
            lines.append(
                f"  * {ch.title}: £{ch.old_price_gbp:.2f} -> £{ch.new_price_gbp:.2f} "
                f"({sign}{ch.delta_gbp:.2f})"
            )

    return "\n".join(lines)
