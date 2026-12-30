
import sqlite3
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATABASE_PATH = (
    PROJECT_ROOT / "operator_app" / "database" / "security_system.db"
)


def add_record(full_name, image_path, description):
    try:
        with sqlite3.connect(DATABASE_PATH) as connection:
            cursor = connection.cursor()
            cursor.execute(
                """
                INSERT INTO watchlist
                (full_name, reference_image_path, description)
                VALUES (?, ?, ?)
                """,
                (full_name.strip(), image_path, description.strip())
            )
            return {
                "success": True,
                "record_id": cursor.lastrowid,
                "message": "Watchlist record added successfully."
            }
    except sqlite3.Error:
        return {
            "success": False,
            "message": "Unable to add watchlist record."
        }


def get_records():
    try:
        with sqlite3.connect(DATABASE_PATH) as connection:
            connection.row_factory = sqlite3.Row
            rows = connection.execute(
                "SELECT * FROM watchlist ORDER BY watchlist_id DESC"
            ).fetchall()
            return [dict(row) for row in rows]
    except sqlite3.Error:
        return []


def update_record(record_id, full_name, image_path, description):
    try:
        with sqlite3.connect(DATABASE_PATH) as connection:
            cursor = connection.cursor()
            cursor.execute(
                """
                UPDATE watchlist
                SET full_name = ?, reference_image_path = ?, description = ?
                WHERE watchlist_id = ?
                """,
                (full_name.strip(), image_path, description.strip(), record_id)
            )
            return cursor.rowcount > 0
    except sqlite3.Error:
        return False


def delete_record(record_id):
    try:
        with sqlite3.connect(DATABASE_PATH) as connection:
            cursor = connection.cursor()
            cursor.execute(
                "DELETE FROM watchlist WHERE watchlist_id = ?",
                (record_id,)
            )
            return cursor.rowcount > 0
    except sqlite3.Error:
        return False

def get_record(record_id):
    try:
        with sqlite3.connect(DATABASE_PATH) as connection:
            connection.row_factory = sqlite3.Row
            row = connection.execute(
                "SELECT * FROM watchlist WHERE watchlist_id = ?",
                (record_id,)
            ).fetchone()

            return dict(row) if row else None
    except sqlite3.Error:
        return None
