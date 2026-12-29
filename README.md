# Book Tracker

This repository combines two deliverables:

1. **Python catalog reporter & test suite** (`books.json`, `report.py`, `tests/test_report.py`, `CLAUDE.md`) backed by the **Travel**, **Mystery**, and **Science** categories from [books.toscrape.com](https://books.toscrape.com).
2. **Book Tracker web app** (`book-tracker/`) — a clean, minimalist light-glassmorphism web UI with full CRUD, reading progress bars, status filters, live search, summary stats, and `localStorage` persistence.

## Quick Start

### Run the Python report
```bash
uv run python report.py
```

### Run the test suite
```bash
uv run pytest
```

### Open the Web App
Open [`book-tracker/index.html`](book-tracker/index.html) directly in a browser (no build step required), or serve it locally:
```bash
python -m http.server 8080 --directory book-tracker
```

## Refreshing `books.json`

Follow the rules in [`CLAUDE.md`](CLAUDE.md):
1. Only target `https://books.toscrape.com`.
2. Map the category URLs first (e.g., with Firecrawl's map tool when `FIRECRAWL_API_KEY` is configured in your environment, or by reading the sidebar on `index.html`). Do **not** run a full-site crawl without asking first.
3. Scrape **only** `Travel`, `Mystery`, and `Science` (including pagination links), saving each entry with exact types:
   - `title` (`str`, full title with no `"..."`)
   - `category` (`"Travel" | "Mystery" | "Science"`)
   - `price` (`float` in GBP, never a string)
   - `rating` (`int`, 1–5)
   - `in_stock` (`bool`)
4. Never print, log, write, or commit `FIRECRAWL_API_KEY`.
5. Run `uv run python report.py` and `uv run pytest` to confirm totals.

## Manual Browser Spot-Check Notes

Verified category totals and overall metrics against `books.toscrape.com`:

- **Total books:** 57 (overall avg **£33.61**)
- **Cheapest book:** *The Origin of Species* (**£10.01**)
- **5-star books:** 8

Sample records checked per category:

- **Travel** (11 books, avg **£39.79**)
  - *It's Only the Himalayas* — £45.17, 2/5, in stock
  - *Full Moon over Noah’s Ark: An Odyssey to Mount Ararat and Beyond* — £49.43, 4/5, in stock
  - *See America: A Celebration of Our National Parks & Treasured Sites* — £48.87, 3/5, in stock
- **Mystery** (32 books, avg **£31.72**)
  - *Sharp Objects* — £47.82, 4/5, in stock
  - *In a Dark, Dark Wood* — £19.63, 1/5, in stock
  - *The Past Never Ends* — £56.50, 4/5, in stock
- **Science** (14 books, avg **£33.09**)
  - *The Most Perfect Thing: Inside (and Outside) a Bird's Egg* — £42.96, 4/5, in stock
  - *Immunity: How Elie Metchnikoff Changed the Course of Modern Medicine* — £57.36, 5/5, in stock
  - *Sorting the Beef from the Bull: The Science of Food Fraud Forensics* — £44.74, 4/5, in stock

## Assignment 4: MCP Firecrawl Book Tracker (`src/` & `data/books.json`)

Includes a strict **Pydantic v2** catalog parser, snapshot diff/price tracker, Firecrawl MCP server config (`.mcp.json`, no hardcoded keys), and CLI:

- `uv run python -m src.main parse --input <scraped.md> --output data/books.json` — parses Firecrawl Markdown listings into validated `data/books.json` and reports added/removed/price changes.
- `uv run python -m src.main report` — prints total books, min/max/average price in GBP, top 5 cheapest books, and optional diff against `--previous <old.json>`.
- `uv run pytest -v` — runs `tests/test_report.py`, `tests/test_parser.py`, and `tests/test_tracker.py`.

