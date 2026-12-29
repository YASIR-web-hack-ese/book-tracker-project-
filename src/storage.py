"""JSON persistence helpers for validated BookCatalog snapshots."""

from __future__ import annotations

from pathlib import Path

from src.models import BookCatalog

DEFAULT_DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "books.json"


def save_catalog(catalog: BookCatalog, path: Path = DEFAULT_DATA_PATH) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(catalog.model_dump_json(indent=2) + "\n", encoding="utf-8")
    return path


def load_catalog(path: Path = DEFAULT_DATA_PATH) -> BookCatalog | None:
    if not path.exists():
        return None
    raw = path.read_text(encoding="utf-8")
    return BookCatalog.model_validate_json(raw)
