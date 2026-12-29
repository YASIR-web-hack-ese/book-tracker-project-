from __future__ import annotations

from pathlib import Path

from src.main import main as cli_main
from src.models import Book, BookCatalog
from src.storage import load_catalog, save_catalog
from src.tracker import compute_stats, diff_catalogs, format_report


def _book(title: str, price: float, slug: str, rating: int = 4) -> Book:
    return Book(
        title=title,
        price_gbp=price,
        availability="In stock",
        rating=rating,
        url=f"https://books.toscrape.com/catalogue/{slug}/index.html",
    )


def test_json_save_and_load_roundtrip(tmp_path: Path) -> None:
    path = tmp_path / "data" / "books.json"
    assert load_catalog(path) is None

    catalog = BookCatalog(
        source_url="https://books.toscrape.com/",
        total_books=2,
        books=[_book("Book A", 12.5, "book-a"), _book("Book B", 25.0, "book-b", rating=5)],
    )
    save_catalog(catalog, path)
    loaded = load_catalog(path)
    assert loaded is not None
    assert loaded.total_books == 2
    assert [b.title for b in loaded.books] == ["Book A", "Book B"]
    assert loaded.books[0].price_gbp == 12.5


def test_diff_catalogs_detects_added_removed_and_price_changes() -> None:
    old = BookCatalog(
        source_url="https://books.toscrape.com/",
        total_books=2,
        books=[
            _book("Shared Book", 20.0, "shared"),
            _book("Removed Book", 15.0, "removed"),
        ],
    )
    new = BookCatalog(
        source_url="https://books.toscrape.com/",
        total_books=2,
        books=[
            _book("Shared Book", 17.5, "shared"),
            _book("New Book", 30.0, "new"),
        ],
    )

    diff = diff_catalogs(old, new)
    assert [b.title for b in diff.added] == ["New Book"]
    assert [b.title for b in diff.removed] == ["Removed Book"]
    assert len(diff.price_changes) == 1
    change = diff.price_changes[0]
    assert change.old_price_gbp == 20.0
    assert change.new_price_gbp == 17.5
    assert change.delta_gbp == -2.5

    stats = compute_stats(new)
    assert stats.min_price_gbp == 17.5
    assert stats.max_price_gbp == 30.0
    assert stats.avg_price_gbp == 23.75


def test_cli_parse_and_report(tmp_path: Path, capsys) -> None:
    md_file = tmp_path / "sample.md"
    out_json = tmp_path / "books.json"
    md_file.write_text(
        "### [Alpha](catalogue/alpha/index.html)\n"
        "- Price: £19.99\n- Availability: In stock\n- Rating: Four\n\n"
        "### [Beta](catalogue/beta/index.html)\n"
        "- Price: £9.50\n- Availability: In stock\n- Rating: Five\n",
        encoding="utf-8",
    )

    code_parse = cli_main(["parse", "--input", str(md_file), "--output", str(out_json)])
    assert code_parse == 0
    assert out_json.exists()

    code_report = cli_main(["report", "--data", str(out_json)])
    out = capsys.readouterr().out
    assert code_report == 0
    assert "Total books: 2" in out
    assert "Min price: £9.50" in out
    assert "Max price: £19.99" in out
    assert "Beta" in out

    missing_code = cli_main(["report", "--data", str(tmp_path / "missing.json")])
    assert missing_code == 1
    assert format_report(load_catalog(out_json)).startswith("MCP Firecrawl")  # type: ignore[arg-type]
