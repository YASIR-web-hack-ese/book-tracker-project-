"""Strict Pydantic v2 schemas for validated book catalogs."""

from __future__ import annotations

import re
from datetime import datetime, timezone
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, HttpUrl, field_validator

RATING_WORDS: dict[str, int] = {
    "one": 1,
    "two": 2,
    "three": 3,
    "four": 4,
    "five": 5,
}


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class Book(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    title: str = Field(min_length=1)
    price_gbp: float = Field(gt=0)
    availability: str = Field(min_length=1)
    rating: int = Field(ge=1, le=5)
    url: HttpUrl
    scraped_at: datetime = Field(default_factory=utc_now)

    @field_validator("price_gbp", mode="before")
    @classmethod
    def normalize_price(cls, value: Any) -> float:
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            return float(value)
        if isinstance(value, str):
            match = re.search(r"£?\s*([0-9]+(?:\.[0-9]+)?)", value.strip())
            if not match:
                raise ValueError(f"Invalid GBP price: {value!r}")
            return float(match.group(1))
        raise ValueError(f"Invalid GBP price type: {type(value).__name__}")

    @field_validator("rating", mode="before")
    @classmethod
    def normalize_rating(cls, value: Any) -> int:
        if isinstance(value, int) and not isinstance(value, bool):
            return value
        if isinstance(value, str):
            cleaned = value.strip().lower()
            if cleaned in RATING_WORDS:
                return RATING_WORDS[cleaned]
            if cleaned.isdigit():
                return int(cleaned)
        raise ValueError(f"Invalid rating value: {value!r}")


class BookCatalog(BaseModel):
    model_config = ConfigDict(extra="forbid")

    source_url: HttpUrl
    scraped_at: datetime = Field(default_factory=utc_now)
    total_books: int = Field(ge=0)
    books: list[Book]
