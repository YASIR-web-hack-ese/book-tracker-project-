from pathlib import Path

import report


SAMPLE_BOOKS = [
    {
        "title": "Alpine Journey",
        "category": "Travel",
        "price": 40.0,
        "rating": 5,
        "in_stock": True,
    },
    {
        "title": "Coastline Notes",
        "category": "Travel",
        "price": 20.0,
        "rating": 3,
        "in_stock": True,
    },
    {
        "title": "Locked Room",
        "category": "Mystery",
        "price": 15.5,
        "rating": 5,
        "in_stock": False,
    },
    {
        "title": "Quantum Basics",
        "category": "Science",
        "price": 24.5,
        "rating": 4,
        "in_stock": True,
    },
]


def test_overall_metrics() -> None:
    assert report.total_books(SAMPLE_BOOKS) == 4
    assert report.average_price(SAMPLE_BOOKS) == 25.0
    cheapest = report.cheapest_book(SAMPLE_BOOKS)
    assert cheapest is not None
    assert cheapest["title"] == "Locked Room"
    assert cheapest["price"] == 15.5
    assert report.five_star_count(SAMPLE_BOOKS) == 2


def test_category_summary() -> None:
    summary = report.category_summary(SAMPLE_BOOKS)
    assert summary["Travel"]["count"] == 2
    assert summary["Travel"]["average_price"] == 30.0
    assert summary["Mystery"]["count"] == 1
    assert summary["Mystery"]["average_price"] == 15.5
    assert summary["Science"]["count"] == 1
    assert summary["Science"]["average_price"] == 24.5


def test_zero_five_star_books() -> None:
    books = [
        {
            "title": "Plain Atlas",
            "category": "Travel",
            "price": 12.0,
            "rating": 2,
            "in_stock": True,
        },
        {
            "title": "Star Chart",
            "category": "Science",
            "price": 18.0,
            "rating": 4,
            "in_stock": True,
        },
    ]
    assert report.five_star_count(books) == 0
    output = report.format_report(books)
    assert "5-star books: 0" in output


def test_missing_books_file_exits_cleanly(tmp_path: Path, capsys) -> None:
    missing = tmp_path / "does_not_exist.json"
    code = report.main(missing)
    captured = capsys.readouterr()
    assert code == 1
    assert "Missing data file" in captured.out
    assert "Traceback" not in captured.out
    assert "Traceback" not in captured.err


def test_invalid_json_file_exits_cleanly(tmp_path: Path, capsys) -> None:
    broken = tmp_path / "broken.json"
    broken.write_text("{not valid json", encoding="utf-8")
    code = report.main(broken)
    captured = capsys.readouterr()
    assert code == 1
    assert "Invalid JSON" in captured.out
    assert "Traceback" not in captured.out
    assert "Traceback" not in captured.err
