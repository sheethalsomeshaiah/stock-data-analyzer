# Stock Data Analyzer

Downloads historical stock market data (OHLCV) via Yahoo Finance and stores it in PostgreSQL for analysis.

## What it does

- Fetches the last 5 years of daily OHLCV (Open, High, Low, Close, Volume) for a configurable ticker
- Creates a `stock_data` table in Postgres and inserts rows, skipping duplicates by date
- Runs as a one-off job (e.g. in Docker) to backfill or refresh data

## Prerequisites

- [Docker](https://docs.docker.com/get-docker/) and Docker Compose (or Python 3.11+ and a local Postgres instance for local runs)

## Quick start (Docker)

1. **Clone and go to the project**
   ```bash
   cd stock-data-analyzer
   ```

2. **Configure environment**
   - Copy the example env and edit as needed, or create a `.env` in the project root:
   ```env
   # Database (used by both app and Postgres container)
   DB_HOST=postgres
   DB_NAME=stock_historical_data
   DB_USER=your_db_user
   DB_PASSWORD=your_db_password
   DB_PORT=5432

   # Market data (e.g. last 5 years)
   TICKER=NVDA
   START=2020-01-01
   END=2025-01-01
   ```
   - For a **first-time** run, any `DB_USER`/`DB_PASSWORD`/`DB_NAME` are fine; Postgres will initialize with these. If you already have a Postgres volume from an older run, either use the same credentials or remove the volume: `docker compose down -v`, then `docker compose up --build`.

3. **Run**
   ```bash
   docker compose up --build
   ```
   The app waits for Postgres, applies the schema, downloads data for the ticker/range, and inserts into `stock_data`. You’ll see lines like:
   - `Inserted 1760 rows`
   - `Skipped N rows (duplicate date)`

## Running locally (no Docker)

1. Create a Python virtualenv and install dependencies:
   ```bash
   python -m venv .venv
   source .venv/bin/activate   # Windows: .venv\Scripts\activate
   pip install -r app/requirements.txt
   ```

2. Set `.env` with **local** DB settings, e.g.:
   - `DB_HOST=localhost`
   - `DB_PORT=5432`
   - `DB_USER`, `DB_PASSWORD`, `DB_NAME` matching your Postgres

3. Apply the schema once (e.g. `psql -f app/schema.sql` or run a small script that uses `init_db()` from `app/db.py`).

4. Run the app from the `app` directory so it finds `schema.sql`:
   ```bash
   cd app && python main.py
   ```

## Project structure

```
stock-data-analyzer/
├── app/
│   ├── main.py              # Entry: wait for DB, init schema, download, insert
│   ├── download_market_data.py  # Fetches OHLCV via yfinance
│   ├── db.py                # Postgres connection and init_db (runs schema.sql)
│   ├── schema.sql           # DROP + CREATE stock_data table
│   └── requirements.txt     # Python dependencies
├── docker-compose.yml       # Postgres + app services
├── Dockerfile               # Builds app image (Python 3.11-slim)
├── .env                     # Not committed; DB and TICKER/START/END
└── README.md
```

## Environment variables

| Variable        | Description |
|----------------|-------------|
| `DB_HOST`      | Postgres host (`postgres` in Docker, `localhost` locally) |
| `DB_PORT`      | Postgres port (default `5432`) |
| `DB_NAME`      | Database name |
| `DB_USER`      | Postgres user (must match container init if using existing volume) |
| `DB_PASSWORD`  | Postgres password |
| `TICKER`       | Stock symbol (e.g. `NVDA`, `AAPL`) |
| `START`        | Start date for history, e.g. 5 years ago (YYYY-MM-DD) |
| `END`          | End date for history (YYYY-MM-DD) |

## Database schema

Table `stock_data`:

| Column  | Type    | Description        |
|---------|---------|--------------------|
| date    | DATE    | Primary key        |
| high    | NUMERIC | High price         |
| low     | NUMERIC | Low price          |
| open    | NUMERIC | Open price         |
| close   | NUMERIC | Close price        |
| volume  | BIGINT  | Trading volume     |

Re-running with the same date range will skip existing dates (`ON CONFLICT (date) DO NOTHING`).

## License

Use and modify as you like; no license file included in this repo.
