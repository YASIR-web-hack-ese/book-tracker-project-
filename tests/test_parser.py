from __future__ import annotations

import pytest
from pydantic import ValidationError

from src.models import Book
from src.parser import parse_markdown_catalog, parse_price_gbp, parse_rating, resolve_book_url

SAMPLE_MD = """
### [A Light in the Attic](catalogue/a-light-in-the-attic_1000/index.html)
- Price: £51.77
- Availability: In stock
- Rating: Three

### [Tipping the Velvet](https://books.toscrape.com/catalogue/tipping-the-velvet_999/index.html)
- Price: £53.74
- Availability: In stock
- Rating: One
"""


def test_parse_markdown_catalog_normalizes_fields() -> None:
    catalog = parse_markdown_catalog(SAMPLE_MD, source_url="https://books.toscrape.com/")
    assert catalog.total_books == 2
    first, second = catalog.books
    assert first.title == "A Light in the Attic"
    assert first.price_gbp == 51.77
    assert first.rating == 3
    assert first.availability == "In stock"
    assert str(first.url) == "https://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html"
    assert second.rating == 1
    assert str(second.url) == "https://books.toscrape.com/catalogue/tipping-the-velvet_999/index.html"


def test_price_rating_and_url_helpers() -> None:
    assert parse_price_gbp("£10.01") == 10.01
    assert parse_price_gbp("Â£25.50") == 25.5
    assert parse_rating("Five") == 5
    assert parse_rating("4") == 4
    assert (
        resolve_book_url("catalogue/x/index.html", "https://books.toscrape.com/")
        == "https://books.toscrape.com/catalogue/x/index.html"
    )


def test_validation_errors_on_malformed_entries() -> None:
    with pytest.raises(ValidationError):
        Book(
            title="Bad Book",
            price_gbp=-5.0,
            availability="In stock",
            rating=3,
            url="https://books.toscrape.com/catalogue/bad/index.html",
        )

    with pytest.raises(ValidationError):
        Book(
            title="Bad Rating",
            price_gbp=12.0,
            availability="In stock",
            rating=7,
            url="https://books.toscrape.com/catalogue/bad/index.html",
        )

    with pytest.raises(ValidationError):
        Book(
            title="Bad URL",
            price_gbp=12.0,
            availability="In stock",
            rating=4,
            url="not-a-url",
        )

    with pytest.raises(ValueError, match="No book entries"):
        parse_markdown_catalog("no books here")

    with pytest.raises(ValueError, match="Missing price"):
        parse_markdown_catalog("### [Broken](catalogue/b/index.html)\n- Availability: In stock\n- Rating: Two")
