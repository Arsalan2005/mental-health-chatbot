import os
import json
import sqlite3
from datetime import datetime, date
from typing import List, Optional, Dict, Any


def _default_db_path() -> str:
    base = os.path.dirname(os.path.dirname(__file__))  # backend/
    return os.path.join(base, 'journal.db')


class SQLiteJournalStorage:
    def __init__(self, db_path: Optional[str] = None):
        self.db_path = db_path or _default_db_path()
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self._init_db()

    def _connect(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self):
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS journal_entries (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id TEXT NOT NULL,
                    date TEXT NOT NULL,
                    content TEXT NOT NULL,
                    mood_rating INTEGER NULL,
                    tags TEXT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )
            conn.commit()

    # Helpers
    @staticmethod
    def _serialize_tags(tags: Optional[List[str]]) -> Optional[str]:
        if tags is None:
            return None
        return json.dumps(tags)

    @staticmethod
    def _deserialize_tags(tags_text: Optional[str]) -> Optional[List[str]]:
        if not tags_text:
            return None
        try:
            return json.loads(tags_text)
        except Exception:
            return None

    # CRUD
    def add_entry(self, user_id: str, entry: Dict[str, Any]) -> Dict[str, Any]:
        created_at = datetime.now().isoformat()
        with self._connect() as conn:
            cur = conn.execute(
                """
                INSERT INTO journal_entries (user_id, date, content, mood_rating, tags, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    user_id,
                    entry["date"],
                    entry["content"],
                    entry.get("mood_rating"),
                    self._serialize_tags(entry.get("tags")),
                    created_at,
                ),
            )
            conn.commit()
            new_id = str(cur.lastrowid)
        entry_out = dict(entry)
        entry_out.update({"id": new_id, "created_at": created_at, "user_id": user_id})
        return entry_out

    def get_entries(
        self,
        user_id: str,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        limit: int = 10,
    ) -> List[Dict[str, Any]]:
        sql = "SELECT * FROM journal_entries WHERE user_id = ?"
        params: List[Any] = [user_id]
        if start_date:
            sql += " AND date >= ?"
            params.append(start_date.isoformat())
        if end_date:
            sql += " AND date <= ?"
            params.append(end_date.isoformat())
        sql += " ORDER BY date DESC, id DESC LIMIT ?"
        params.append(limit)

        with self._connect() as conn:
            rows = conn.execute(sql, tuple(params)).fetchall()

        results: List[Dict[str, Any]] = []
        for r in rows:
            results.append(
                {
                    "id": str(r["id"]),
                    "user_id": r["user_id"],
                    "date": r["date"],
                    "content": r["content"],
                    "mood_rating": r["mood_rating"],
                    "tags": self._deserialize_tags(r["tags"]),
                    "created_at": r["created_at"],
                }
            )
        return results

    def delete_entry(self, user_id: str, entry_id: str) -> Dict[str, Any]:
        with self._connect() as conn:
            cur = conn.execute(
                "DELETE FROM journal_entries WHERE id = ? AND user_id = ?",
                (entry_id, user_id),
            )
            conn.commit()
            if cur.rowcount == 0:
                return {"success": False, "message": "Entry not found"}
        return {"success": True, "message": "Entry deleted successfully"}

    def get_all_for_user(self, user_id: str) -> List[Dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM journal_entries WHERE user_id = ? ORDER BY date DESC, id DESC",
                (user_id,),
            ).fetchall()
        res: List[Dict[str, Any]] = []
        for r in rows:
            res.append(
                {
                    "id": str(r["id"]),
                    "user_id": r["user_id"],
                    "date": r["date"],
                    "content": r["content"],
                    "mood_rating": r["mood_rating"],
                    "tags": self._deserialize_tags(r["tags"]),
                    "created_at": r["created_at"],
                }
            )
        return res

