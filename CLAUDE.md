# Book tracker

A Python book catalog tracker and summary reporter backed by data scraped from
[books.toscrape.com](https://books.toscrape.com) (Travel, Mystery, and Science
categories), paired with a standalone light-glassmorphism web app in
`book-tracker/`.

## Common commands

- `uv run python report.py` — print summary metrics from `books.json` (total
  books, overall average price, cheapest book, 5-star count, and per-category
  counts and average prices).
- `uv run pytest` — run unit tests in `tests/test_report.py`.

## Rules

- Only target `https://books.toscrape.com`.
- Always map category URLs before scraping specific categories.
- Do **not** run a full-site crawl without asking the user first.
- Store prices in `books.json` as numeric GBP floats (e.g. `10.01`), never
  strings.
- Never print, log, write, save, or commit `FIRECRAWL_API_KEY` anywhere in the
  repository.
