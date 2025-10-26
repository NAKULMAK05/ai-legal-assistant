import os
import re
import sqlite3
from typing import List, Dict, Any, Optional


class IPCSqliteClient:
    def __init__(self, db_path: Optional[str] = None) -> None:
        if db_path:
            self.db_path = db_path
        else:
            self.db_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data", "ipc.db"))
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self.init_schema()  # ✅ Ensure table exists on init

    def _conn(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def init_schema(self) -> None:
        with self._conn() as con:
            con.execute("""
                CREATE TABLE IF NOT EXISTS ipc_sections (
                    section TEXT PRIMARY KEY,
                    description TEXT,
                    offense TEXT,
                    punishment TEXT
                )
            """)
            con.execute("""
                CREATE TABLE IF NOT EXISTS cases_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    parties TEXT,
                    jurisdiction TEXT,
                    doc_type TEXT,
                    statutes TEXT,
                    created_at TEXT
                )
            """)

    def upsert_many(self, rows: List[Dict[str, str]]) -> int:
        with self._conn() as con:
            cur = con.executemany("""
                INSERT INTO ipc_sections(section, description, offense, punishment)
                VALUES(:section, :description, :offense, :punishment)
                ON CONFLICT(section) DO UPDATE SET
                  description=excluded.description,
                  offense=excluded.offense,
                  punishment=excluded.punishment
            """, rows)
            return cur.rowcount or len(rows)

    def count(self) -> int:
        with self._conn() as con:
            cur = con.execute("SELECT COUNT(1) FROM ipc_sections")
            (n,) = cur.fetchone()
            return int(n)

    def get_section(self, section: str) -> Optional[Dict[str, Any]]:
        with self._conn() as con:
            cur = con.execute("SELECT section, description, offense, punishment FROM ipc_sections WHERE section = ?", (section,))
            row = cur.fetchone()
            return dict(row) if row else None

    def get_section_loose(self, section: str) -> Optional[Dict[str, Any]]:
        key = re.sub(r"[^0-9A-Za-z]", "", section)
        if not key:
            return None
        like_patterns = [
            key,
            f"Section {key}",
            f"Sec {key}",
            f"IPC {key}",
            f"{key}.",
        ]
        with self._conn() as con:
            for p in like_patterns:
                cur = con.execute("SELECT section, description, offense, punishment FROM ipc_sections WHERE section = ? LIMIT 1", (p,))
                row = cur.fetchone()
                if row:
                    return dict(row)
            for p in like_patterns:
                cur = con.execute("SELECT section, description, offense, punishment FROM ipc_sections WHERE section LIKE ? LIMIT 1", (f"%{p}%",))
                row = cur.fetchone()
                if row:
                    return dict(row)
        return None

    def search(self, query: str, limit: int = 8) -> List[Dict[str, Any]]:
        q = f"%{query.strip()}%"
        with self._conn() as con:
            cur = con.execute("""
                SELECT section, description, offense, punishment
                FROM ipc_sections
                WHERE section LIKE ? OR description LIKE ? OR offense LIKE ? OR punishment LIKE ?
                LIMIT ?
            """, (q, q, q, q, int(limit)))
            return [dict(r) for r in cur.fetchall()]

    # History helpers
    def add_history(self, parties: str, jurisdiction: str, doc_type: str, statutes: List[Dict[str, Any]], created_at: str) -> int:
        sections = []
        for s in statutes or []:
            sec = (s.get('section') if isinstance(s, dict) else None) or ''
            if sec and sec not in sections:
                sections.append(sec)
        statutes_str = ", ".join(sections)
        with self._conn() as con:
            cur = con.execute(
                "INSERT INTO cases_history(parties, jurisdiction, doc_type, statutes, created_at) VALUES(?,?,?,?,?)",
                (parties, jurisdiction, doc_type, statutes_str, created_at)
            )
            return int(cur.lastrowid)

    def list_history(self, limit: int = 100) -> List[Dict[str, Any]]:
        with self._conn() as con:
            cur = con.execute(
                "SELECT id, parties, jurisdiction, doc_type, statutes, created_at FROM cases_history ORDER BY id DESC LIMIT ?",
                (int(limit),)
            )
            return [dict(r) for r in cur.fetchall()]