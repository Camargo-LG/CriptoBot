import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_DIR = os.path.join(BASE_DIR, "data")

os.makedirs(DB_DIR, exist_ok=True)

DB_PATH = os.path.join(DB_DIR, "criptobot.db")


def get_connection():
    return sqlite3.connect(DB_PATH)


def create_tables():
    with get_connection() as conn:
        cursor = conn.cursor()

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS trades (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            asset TEXT NOT NULL,
            type TEXT NOT NULL,
            price REAL NOT NULL,
            quantity REAL NOT NULL,
            total REAL NOT NULL,
            avg_price REAL,
            pnl REAL,
            timestamp TEXT NOT NULL
        )
        """)

        conn.commit()


def save_trade(asset, trade_type, price, quantity, avg_price=None):
    total = price * quantity
    pnl = None

    if trade_type == "SELL" and avg_price is not None:
        pnl = (price - avg_price) * quantity

    with get_connection() as conn:
        cursor = conn.cursor()

        cursor.execute("""
        INSERT INTO trades (
            asset, type, price, quantity, total, avg_price, pnl, timestamp
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, datetime('now'))
        """, (
            asset,
            trade_type,
            price,
            quantity,
            total,
            avg_price,
            pnl
        ))

        conn.commit()