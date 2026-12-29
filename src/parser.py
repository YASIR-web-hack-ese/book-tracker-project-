"""Parsers converting Firecrawl Markdown listings into validated BookCatalog objects."""

from __future__ import annotations

import html
import re
from datetime import datetime, timezone
from urllib.parse import urljoin

from src.models import RATING_WORDS, Book, BookCatalog

DEFAULT_SOURCE_URL = "https://books.toscrape.com/"
RATING_INT_TO_WORD = {v: k.title() for k, v in RATING_WORDS.items()}


def parse_price_gbp(raw: str | float | int) -> float:
    if isinstance(raw, (int, float)) and not isinstance(raw, bool):
        price = float(raw)
    elif isinstance(raw, str):
        cleaned = raw.strip().replace("Â", "")
        match = re.fullmatch(r"£?\s*([0-9]+(?:\.[0-9]{1,2})?)", cleaned)
        if not match:
            raise ValueError(f"Invalid GBP price: {raw!r}")
        price = float(match.group(1))
    else:
        raise ValueError(f"Unsupported price value: {raw!r}")

    if price <= 0:
        raise ValueError(f"Price must be positive, got {price}")
    return round(price, 2)


def parse_rating(raw: str | int) -> int:
    if isinstance(raw, int) and not isinstance(raw, bool):
        rating = raw
    elif isinstance(raw, str):
        cleaned = raw.strip().lower()
        match = re.search(r"\b(one|two|three|four|five|[1-5])\b", cleaned)
        if not match:
            raise ValueError(f"Invalid rating: {raw!r}")
        token = match.group(1)
        rating = RATING_WORDS[token] if token in RATING_WORDS else int(token)
    else:
        raise ValueError(f"Unsupported rating value: {raw!r}")

    if not 1 <= rating <= 5:
        raise ValueError(f"Rating must be between 1 and 5, got {rating}")
    return rating


def resolve_book_url(href: str, base_url: str = DEFAULT_SOURCE_URL) -> str:
    cleaned = href.strip()
    if not cleaned:
        raise ValueError("Book URL cannot be empty.")
    resolved = urljoin(base_url, cleaned)
    if not resolved.startswith(("http://", "https://")):
        raise ValueError(f"Resolved book URL must be HTTP(S), got {resolved!r}")
    return resolved


def parse_markdown_catalog(
    markdown: str,
    *,
    source_url: str = DEFAULT_SOURCE_URL,
    scraped_at: datetime | None = None,
) -> BookCatalog:
    """Parse structured Firecrawl Markdown blocks into a validated BookCatalog.

    Expected block format per book (separated by blank lines or `---`):
    ```markdown
    ### [Book Title](catalogue/book-slug/index.html)
    - Price: £51.77
    - Availability: In stock
    - Rating: Three
    ```
    """
    timestamp = scraped_at or datetime.now(timezone.utc)
    heading_pattern = re.compile(
        r"^###\s+\[(?P<title>[^\]]+)\]\((?P<href>[^)]+)\)\s*$",
        flags=re.MULTILINE,
    )
    matches = list(heading_pattern.finditer(markdown))
    if not matches:
        raise ValueError("No book entries found in Markdown input.")

    books: list[Book] = []
    for idx, match in enumerate(matches):
        start = match.end()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(markdown)
        block = markdown[start:end]

        price_m = re.search(r"(?:Price\s*:\s*)?(£\s*[^\s\n]+)", block, flags=re.I)
        avail_m = re.search(r"Availability\s*:\s*(.+)", block, flags=re.I)
        rating_m = re.search(r"Rating\s*:\s*([A-Za-z0-9]+)", block, flags=re.I)

        if not price_m:
            raise ValueError(f"Missing price for book {match.group('title')!r}")
        if not avail_m:
            raise ValueError(f"Missing availability for book {match.group('title')!r}")
        if not rating_m:
            raise ValueError(f"Missing rating for book {match.group('title')!r}")

        book = Book(
            title=html.unescape(match.group("title")).strip(),
            price_gbp=parse_price_gbp(price_m.group(1)),
            availability=avail_m.group(1).strip(),
            rating=parse_rating(rating_m.group(1)),
            url=resolve_book_url(match.group("href"), base_url=source_url),
            scraped_at=timestamp,
        )
        books.append(book)

    return BookCatalog(
        source_url=source_url,
        scraped_at=timestamp,
        total_books=len(books),
        books=books,
    )


def html_to_firecrawl_markdown(html_text: str) -> str:
    """Convert books.toscrape.com listing HTML into Firecrawl-style Markdown."""
    articles = re.findall(
        r'<article class="product_pod">(.*?)</article>', html_text, flags=re.S
    )
    sections: list[str] = []
    for block in articles:
        link_m = re.search(r'<h3>\s*<a[^>]*href="([^"]+)"[^>]*title="([^"]+)"', block)
        price_m = re.search(r'class="price_color"[^>]*>[^0-9]*([0-9]+\.[0-9]+)<', block)
        rating_m = re.search(r'class="star-rating\s+(One|Two|Three|Four|Five)"', block)
        stock_m = re.search(r'class="instock availability"[^>]*>(.*?)</p>', block, re.S)
        if not (link_m and price_m and rating_m and stock_m):
            continue
        href = link_m.group(1).strip()
        title = html.unescape(link_m.group(2)).strip()
        price = price_m.group(1).strip()
        rating_word = rating_m.group(1).strip()
        availability = " ".join(re.sub(r"<[^>]+>", "", stock_m.group(1)).split())
        sections.append(
            f"### [{title}]({href})\n"
            f"- Price: £{price}\n"
            f"- Availability: {availability}\n"
            f"- Rating: {rating_word}"
        )
    return "\n\n".join(sections) + ("\n" if sections else "")
