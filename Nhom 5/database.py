import os
import sqlite3
from datetime import datetime
from typing import Iterable, Mapping, Optional, List, Dict, Any

DB_NAME = "orders.db"
DB_PATH = os.path.join(os.path.dirname(__file__), DB_NAME)


def _connect():
    return sqlite3.connect(DB_PATH)


def initialize_database():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    with _connect() as conn:
        cur = conn.cursor()
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS menu_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                code TEXT UNIQUE,
                name TEXT NOT NULL,
                price INTEGER NOT NULL,
                image TEXT,
                available INTEGER NOT NULL DEFAULT 1
            )
            """
        )
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                client_ip TEXT,
                client_port INTEGER,
                created_at TEXT NOT NULL,
                total_price INTEGER NOT NULL
            )
            """
        )
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS order_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id INTEGER NOT NULL,
                menu_code TEXT,
                item_name TEXT NOT NULL,
                quantity INTEGER NOT NULL,
                price INTEGER NOT NULL,
                FOREIGN KEY(order_id) REFERENCES orders(id)
            )
            """
        )
        try:
            cur.execute(
                "ALTER TABLE menu_items ADD COLUMN available INTEGER NOT NULL DEFAULT 1"
            )
        except sqlite3.OperationalError:
            pass
        conn.commit()


def seed_menu(items: Iterable[Mapping[str, Optional[str]]]):
    with _connect() as conn:
        cur = conn.cursor()
        for item in items:
            cur.execute(
                """
                INSERT OR IGNORE INTO menu_items (code, name, price, image, available)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    item.get("code"),
                    item.get("name"),
                    item.get("price"),
                    item.get("image"),
                    1 if item.get("available", True) else 0,
                ),
            )

            cur.execute(
                """
                UPDATE menu_items
                SET name = ?, price = ?, image = ?, available = ?
                WHERE code = ?
                """,
                (
                    item.get("name"),
                    item.get("price"),
                    item.get("image"),
                    1 if item.get("available", True) else 0,
                    item.get("code"),
                ),
            )
        conn.commit()


def save_order(client_address, items: Iterable[Mapping[str, int]], total_price: int):
    created_at = datetime.now().isoformat(timespec="seconds")

    with _connect() as conn:
        cur = conn.cursor()
        client_ip, client_port = (
            (client_address[0], client_address[1])
            if isinstance(client_address, tuple)
            else (None, None)
        )
        cur.execute(
            """
            INSERT INTO orders (client_ip, client_port, created_at, total_price)
            VALUES (?, ?, ?, ?)
            """,
            (client_ip, client_port, created_at, total_price),
        )
        order_id = cur.lastrowid

        for item in items:
            cur.execute(
                """
                INSERT INTO order_items (
                    order_id, menu_code, item_name, quantity, price
                )
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    order_id,
                    item.get("code"),
                    item.get("name"),
                    item.get("quantity"),
                    item.get("price"),
                ),
            )
        conn.commit()


def fetch_menu_items() -> List[Dict[str, Any]]:
    with _connect() as conn:
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()
        rows = cur.execute(
            """
            SELECT code, name, price, image, available
            FROM menu_items
            ORDER BY CAST(code AS INTEGER)
            """
        ).fetchall()
        return [dict(row) for row in rows]


def fetch_recent_orders(limit: int = 20) -> List[Dict[str, Any]]:
    with _connect() as conn:
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()
        orders = cur.execute(
            """
            SELECT id, client_ip, client_port, created_at, total_price
            FROM orders
            ORDER BY datetime(created_at) DESC, id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()

        result: List[Dict[str, Any]] = []
        for order in orders:
            items = cur.execute(
                """
                SELECT item_name, quantity, price
                FROM order_items
                WHERE order_id = ?
                ORDER BY id
                """,
                (order["id"],),
            ).fetchall()
            result.append(
                {
                    "order": dict(order),
                    "items": [dict(item) for item in items],
                }
            )
        return result


def update_menu_availability(code: str, available: bool):
    with _connect() as conn:
        cur = conn.cursor()
        cur.execute(
            """
            UPDATE menu_items
            SET available = ?
            WHERE code = ?
            """,
            (1 if available else 0, code),
        )
        conn.commit()


def clear_order_history():
    with _connect() as conn:
        cur = conn.cursor()
        cur.execute("DELETE FROM order_items")
        cur.execute("DELETE FROM orders")
        conn.commit()

