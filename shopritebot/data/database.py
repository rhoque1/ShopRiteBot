import sqlite3

DB_PATH = "prices.db"

def init_database():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS price_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_name TEXT,
            price REAL,
            unit_price_text TEXT,
            unit_price_per_oz REAL,
            store_id TEXT,
            scraped_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()

def save_to_database(items: list, store_id: str):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    for item in items:
        cursor.execute("""
            SELECT id FROM price_history 
            WHERE product_name = ? AND store_id = ? AND DATE(scraped_at) = DATE('now')
        """, (item["name"], store_id))
        if cursor.fetchone() is None:
            cursor.execute("""
                INSERT INTO price_history (product_name, price, unit_price_text, unit_price_per_oz, store_id)
                VALUES (?, ?, ?, ?, ?)
            """, (item["name"], item["price"], item["unit_price_text"], item.get("unit_price_per_oz"), store_id))
    conn.commit()
    conn.close()
    print(f"Saved {len(items)} items to database")

def get_price_history(product_name: str) -> list:
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    rows = cursor.execute("""
        SELECT price, scraped_at FROM price_history
        WHERE product_name = ?
        ORDER BY scraped_at ASC
    """, (product_name,)).fetchall()
    conn.close()
    return rows