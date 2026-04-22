import sqlite3
import json
import os
from datetime import datetime
from typing import Optional, List, Dict

DB_PATH = os.path.expanduser("~/.passkeeper/vault.db")


class Vault:
    def __init__(self, db_path: str = None):
        self.db_path = db_path or DB_PATH
        self._init_db()

    def _init_db(self):
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS config (
                    key TEXT PRIMARY KEY,
                    value TEXT
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS entries (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    username TEXT,
                    password_encrypted BLOB NOT NULL,
                    url TEXT,
                    notes TEXT,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
            """)
            conn.commit()

    def get_config(self, key: str) -> Optional[str]:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute("SELECT value FROM config WHERE key = ?", (key,))
            row = cursor.fetchone()
            return row[0] if row else None

    def set_config(self, key: str, value: str):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "INSERT OR REPLACE INTO config (key, value) VALUES (?, ?)",
                (key, value)
            )
            conn.commit()

    def add_entry(self, title: str, encrypted_password: bytes,
                 username: str = None, url: str = None, notes: str = None):
        now = datetime.utcnow().isoformat()
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """INSERT INTO entries 
                (title, username, password_encrypted, url, notes, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (title, username, encrypted_password, url, notes, now, now)
            )
            conn.commit()

    def get_entry(self, entry_id: int) -> Optional[Dict]:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                "SELECT id, title, username, password_encrypted, url, notes, created_at, updated_at FROM entries WHERE id = ?",
                (entry_id,)
            )
            row = cursor.fetchone()
            if not row:
                return None
            return {
                "id": row[0],
                "title": row[1],
                "username": row[2],
                "password": row[3],
                "url": row[4],
                "notes": row[5],
                "created_at": row[6],
                "updated_at": row[7]
            }

    def get_all_entries(self) -> List[Dict]:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                "SELECT id, title, username, password_encrypted, url, notes, created_at, updated_at FROM entries ORDER BY title"
            )
            return [
                {
                    "id": row[0],
                    "title": row[1],
                    "username": row[2],
                    "password": row[3],
                    "url": row[4],
                    "notes": row[5],
                    "created_at": row[6],
                    "updated_at": row[7]
                }
                for row in cursor.fetchall()
            ]

    def update_entry(self, entry_id: int, title: str = None,
                     encrypted_password: bytes = None, username: str = None,
                     url: str = None, notes: str = None):
        entry = self.get_entry(entry_id)
        if not entry:
            raise ValueError("Entry not found")
        now = datetime.utcnow().isoformat()
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """UPDATE entries SET 
                title = COALESCE(?, title),
                username = COALESCE(?, username),
                password_encrypted = COALESCE(?, password_encrypted),
                url = COALESCE(?, url),
                notes = COALESCE(?, notes),
                updated_at = ?
                WHERE id = ?""",
                (title, username, encrypted_password, url, notes, now, entry_id)
            )
            conn.commit()

    def delete_entry(self, entry_id: int):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("DELETE FROM entries WHERE id = ?", (entry_id,))
            conn.commit()

    def export_json(self) -> str:
        entries = self.get_all_entries()
        return json.dumps(entries, indent=2, ensure_ascii=False)

    def import_json(self, data: str):
        entries = json.loads(data)
        for entry in entries:
            self.add_entry(
                title=entry["title"],
                encrypted_password=entry["password"],
                username=entry.get("username"),
                url=entry.get("url"),
                notes=entry.get("notes")
            )