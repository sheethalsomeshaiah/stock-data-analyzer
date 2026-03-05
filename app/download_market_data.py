import yfinance as yf
from dotenv import load_dotenv
import pandas as pd
import os


load_dotenv()


ticker = os.getenv("TICKER")
start = os.getenv("START")
end = os.getenv("END")

def download_market_data(ticker, start, end):
    data = yf.download(ticker, start=start, end=end)
    # Reset the index so "Date" becomes a column instead of the index; this is needed for consistently accessing date data.
    data.reset_index(inplace=True)
    
    # Sometimes, yfinance returns columns with MultiIndex, for example: ('High', 'NVDA').
    # To simplify downstream access (so you can use row["High"]), flatten these columns to single strings.
    if isinstance(data.columns, pd.MultiIndex):
        flat = []
        for col in data.columns.to_flat_index():
            # If the column is a tuple, extract string components.
            if isinstance(col, tuple):
                # First element (e.g. "High" from ("High", "NVDA")), and second if it exists.
                a = str(col[0]) if col[0] is not None else ""
                b = str(col[1]) if len(col) > 1 and col[1] is not None else ""
                # Prefer the first element, unless it's empty or "None", fallback to the second element.
                flat.append(a if a and a != "None" else b)
            else:
                # If the column is not a tuple, just use its value directly.
                flat.append(col)
        # Replace MultiIndex columns with flat, single-level column names.
        data.columns = flat
    return data


