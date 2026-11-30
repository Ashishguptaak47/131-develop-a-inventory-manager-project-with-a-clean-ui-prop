import sqlite3
from datetime import datetime
from typing import List, Dict, Any, Optional

class Database:
    def __init__(self, db_name: str = "inventory.db"):
        self.db_name = db_name
        self.init_db()

    def get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_name)
        conn.row_factory = sqlite3.Row
        return conn

    def init_db(self) -> None:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS items (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    sku TEXT UNIQUE NOT NULL,
                    name TEXT NOT NULL,
                    category TEXT NOT NULL,
                    quantity INTEGER NOT NULL DEFAULT 0,
                    min_threshold INTEGER NOT NULL DEFAULT 5,
                    price REAL NOT NULL DEFAULT 0.0,
                    location TEXT DEFAULT 'Main Store'
                )
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS transactions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    item_id INTEGER NOT NULL,
                    change_amount INTEGER NOT NULL,
                    type TEXT NOT NULL,
                    timestamp TEXT NOT NULL,
                    note TEXT,
                    FOREIGN KEY (item_id) REFERENCES items (id) ON DELETE CASCADE
                )
            """)
            conn.commit()

    def add_item(self, sku: str, name: str, category: str, quantity: int, min_threshold: int, price: float, location: str = "Main Store") -> int:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO items (sku, name, category, quantity, min_threshold, price, location)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (sku, name, category, max(0, quantity), max(0, min_threshold), max(0.0, price), location))
            conn.commit()
            return cursor.lastrowid

    def get_all_items(self) -> List[Dict[str, Any]]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM items ORDER BY id DESC")
            return [dict(row) for row in cursor.fetchall()]

    def get_item_by_id(self, item_id: int) -> Optional[Dict[str, Any]]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM items WHERE id = ?", (item_id,))
            row = cursor.fetchone()
            return dict(row) if row else None

    def update_item(self, item_id: int, sku: str, name: str, category: str, min_threshold: int, price: float, location: str) -> bool:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE items
                SET sku = ?, name = ?, category = ?, min_threshold = ?, price = ?, location = ?
                WHERE id = ?
            """, (sku, name, category, min_threshold, price, location, item_id))
            conn.commit()
            return cursor.rowcount > 0

    def adjust_stock(self, item_id: int, amount: int, trans_type: str, note: str = "") -> int:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT quantity FROM items WHERE id = ?", (item_id,))
            row = cursor.fetchone()
            if not row:
                raise ValueError("Item not found.")

            current_qty = row["quantity"]
            new_qty = current_qty + amount
            if new_qty < 0:
                raise ValueError(f"Insufficient stock. Current stock is {current_qty}.")

            cursor.execute("UPDATE items SET quantity = ? WHERE id = ?", (new_qty, item_id))
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            cursor.execute("""
                INSERT INTO transactions (item_id, change_amount, type, timestamp, note)
                VALUES (?, ?, ?, ?, ?)
            """, (item_id, amount, trans_type, timestamp, note))
            conn.commit()
            return new_qty

    def delete_item(self, item_id: int) -> bool:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM items WHERE id = ?", (item_id,))
            conn.commit()
            return cursor.rowcount > 0

    def get_low_stock_items(self) -> List[Dict[str, Any]]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM items WHERE quantity <= min_threshold ORDER BY quantity ASC")
            return [dict(row) for row in cursor.fetchall()]

    def get_transactions(self) -> List[Dict[str, Any]]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT t.id, t.timestamp, i.sku, i.name as item_name, t.type, t.change_amount, t.note
                FROM transactions t
                JOIN items i ON t.item_id = i.id
                ORDER BY t.id DESC
            """)
            return [dict(row) for row in cursor.fetchall()]
