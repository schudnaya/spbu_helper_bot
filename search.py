import sqlite3
import os
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "database.db")


def get_connection():
    return sqlite3.connect(DB_PATH)


def search_files(query: str, telegram_id: int, limit: int = 3):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT files.id, files.name, files.path, files.external_url
        FROM text_index
        JOIN files ON files.id = text_index.file_id
        WHERE text_index MATCH ?
        LIMIT ?
    """, (query, limit))

    results = cursor.fetchall()

    cursor.execute("""
        INSERT INTO search_logs (telegram_id, query, created_at)
        VALUES (?, ?, ?)
    """, (telegram_id, query, datetime.now().isoformat()))

    conn.commit()
    conn.close()

    return results