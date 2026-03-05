from download_market_data import download_market_data
from db import get_connection, init_db
from dotenv import load_dotenv
import os
import time

load_dotenv()

ticker = os.getenv("TICKER")
start = os.getenv("START")
end = os.getenv("END")

def wait_for_db(max_attempts=30, delay=1):
    """Wait for Postgres to be ready (for Docker startup)."""
    for attempt in range(max_attempts):
        try:
            conn = get_connection()
            conn.close()
            return
        except Exception:
            if attempt == max_attempts - 1:
                raise
            time.sleep(delay)

def main():
    wait_for_db()
    init_db()

    df = download_market_data(ticker, start, end)
    if df is None or df.empty:
        print("No data downloaded. Exiting.")
        return

    conn = get_connection()
    cur = conn.cursor()
    inserted = 0
    skipped_duplicate = 0
    for index, row in df.iterrows():
        date = row["Date"]
        high = row["High"]
        low = row["Low"]
        open_val = row["Open"]
        close = row["Close"]
        volume = row["Volume"]

        cur.execute(
            "INSERT INTO stock_data (date, high, low, open, close, volume) VALUES (%s, %s, %s, %s, %s, %s) ON CONFLICT (date) DO NOTHING",
            (date, high, low, open_val, close, volume),
        )
        if cur.rowcount == 1:
            inserted += 1
        else:
            skipped_duplicate += 1
    conn.commit()
    cur.close()
    conn.close()
    print(f"Inserted {inserted} rows")
    print(f"Skipped {skipped_duplicate} rows (duplicate date)")

if __name__ == "__main__":
    main()