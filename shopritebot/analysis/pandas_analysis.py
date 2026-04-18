import pandas as pd
import sqlite3
from shopritebot.data.database import DB_PATH

def load_price_history() -> pd.DataFrame:
    """Load all price history from the database into a Pandas DataFrame."""
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query("""
        SELECT product_name, price, unit_price_text, unit_price_per_oz, store_id, scraped_at
        FROM price_history
        ORDER BY scraped_at ASC
    """, conn)
    conn.close()
    df['scraped_at'] = pd.to_datetime(df['scraped_at'])
    return df

def summarize_prices(df: pd.DataFrame) -> pd.DataFrame:
    """For each product, compute average, min, max price and number of observations."""
    summary = df.groupby('product_name')['price'].agg(
        avg_price='mean',
        min_price='min',
        max_price='max',
        observations='count'
    ).reset_index()
    summary = summary.sort_values('avg_price')
    return summary

if __name__ == "__main__":
    df = load_price_history()
    print(f"Loaded {len(df)} records from database\n")
    summary = summarize_prices(df)
    print(summary.to_string(index=False))