from __future__ import annotations

import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterable, Mapping, Optional, Sequence, Union


DATABASE_URL = os.getenv("DATABASE_URL", "./email_optimizer.db")

Params = Optional[Union[Sequence[Any], Mapping[str, Any]]]


def _is_postgres() -> bool:
    return DATABASE_URL.startswith("postgresql://") or DATABASE_URL.startswith("postgres://")


SCHEMA_SQLITE = """
CREATE TABLE IF NOT EXISTS campaigns (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  campaign_name TEXT NOT NULL,
  sent_date DATE,
  subject_line TEXT NOT NULL,
  recipient_count INTEGER NOT NULL DEFAULT 0,
  open_count INTEGER NOT NULL DEFAULT 0,
  click_count INTEGER NOT NULL DEFAULT 0,
  conversion_count INTEGER NOT NULL DEFAULT 0,
  send_hour INTEGER CHECK(send_hour BETWEEN 0 AND 23),
  send_day_of_week TEXT,
  audience_segment TEXT NOT NULL DEFAULT 'General',
  campaign_type TEXT DEFAULT 'Promotional',
  open_rate REAL DEFAULT 0.0,
  click_through_rate REAL DEFAULT 0.0,
  conversion_rate REAL DEFAULT 0.0,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS optimizations (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  session_id TEXT UNIQUE NOT NULL,
  campaign_name TEXT NOT NULL,
  target_segment TEXT NOT NULL,
  campaign_type TEXT NOT NULL,
  campaign_goal TEXT,
  key_offer TEXT,
  tone TEXT,
  recipient_count INTEGER DEFAULT 0,
  generated_subjects TEXT NOT NULL,
  generated_bodies TEXT NOT NULL,
  send_time_recommendation TEXT NOT NULL,
  predicted_metrics TEXT NOT NULL,
  actual_open_rate REAL,
  actual_ctr REAL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS ai_cache (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  cache_key TEXT UNIQUE NOT NULL,
  response_data TEXT NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  expires_at TIMESTAMP
);

CREATE TABLE IF NOT EXISTS segment_stats (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  segment TEXT UNIQUE NOT NULL,
  campaign_count INTEGER DEFAULT 0,
  avg_open_rate REAL DEFAULT 0.0,
  avg_ctr REAL DEFAULT 0.0,
  best_send_hour INTEGER,
  best_send_day TEXT,
  top_subject_keywords TEXT,
  last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_campaigns_name ON campaigns(campaign_name);
CREATE INDEX IF NOT EXISTS idx_campaigns_segment ON campaigns(audience_segment);
CREATE INDEX IF NOT EXISTS idx_campaigns_created_at ON campaigns(created_at);
CREATE INDEX IF NOT EXISTS idx_optimizations_session_id ON optimizations(session_id);
CREATE INDEX IF NOT EXISTS idx_optimizations_created_at ON optimizations(created_at);
CREATE INDEX IF NOT EXISTS idx_ai_cache_key ON ai_cache(cache_key);
"""

SCHEMA_POSTGRES_STATEMENTS = [
    """
    CREATE TABLE IF NOT EXISTS campaigns (
      id SERIAL PRIMARY KEY,
      campaign_name TEXT NOT NULL,
      sent_date DATE,
      subject_line TEXT NOT NULL,
      recipient_count INTEGER NOT NULL DEFAULT 0,
      open_count INTEGER NOT NULL DEFAULT 0,
      click_count INTEGER NOT NULL DEFAULT 0,
      conversion_count INTEGER NOT NULL DEFAULT 0,
      send_hour INTEGER CHECK(send_hour BETWEEN 0 AND 23),
      send_day_of_week TEXT,
      audience_segment TEXT NOT NULL DEFAULT 'General',
      campaign_type TEXT DEFAULT 'Promotional',
      open_rate DOUBLE PRECISION DEFAULT 0.0,
      click_through_rate DOUBLE PRECISION DEFAULT 0.0,
      conversion_rate DOUBLE PRECISION DEFAULT 0.0,
      created_at TIMESTAMPTZ DEFAULT NOW()
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS optimizations (
      id SERIAL PRIMARY KEY,
      session_id TEXT UNIQUE NOT NULL,
      campaign_name TEXT NOT NULL,
      target_segment TEXT NOT NULL,
      campaign_type TEXT NOT NULL,
      campaign_goal TEXT,
      key_offer TEXT,
      tone TEXT,
      recipient_count INTEGER DEFAULT 0,
      generated_subjects TEXT NOT NULL,
      generated_bodies TEXT NOT NULL,
      send_time_recommendation TEXT NOT NULL,
      predicted_metrics TEXT NOT NULL,
      actual_open_rate DOUBLE PRECISION,
      actual_ctr DOUBLE PRECISION,
      created_at TIMESTAMPTZ DEFAULT NOW()
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS ai_cache (
      id SERIAL PRIMARY KEY,
      cache_key TEXT UNIQUE NOT NULL,
      response_data TEXT NOT NULL,
      created_at TIMESTAMPTZ DEFAULT NOW(),
      expires_at TIMESTAMPTZ
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS segment_stats (
      id SERIAL PRIMARY KEY,
      segment TEXT UNIQUE NOT NULL,
      campaign_count INTEGER DEFAULT 0,
      avg_open_rate DOUBLE PRECISION DEFAULT 0.0,
      avg_ctr DOUBLE PRECISION DEFAULT 0.0,
      best_send_hour INTEGER,
      best_send_day TEXT,
      top_subject_keywords TEXT,
      last_updated TIMESTAMPTZ DEFAULT NOW()
    )
    """,
    "CREATE INDEX IF NOT EXISTS idx_campaigns_name ON campaigns(campaign_name)",
    "CREATE INDEX IF NOT EXISTS idx_campaigns_segment ON campaigns(audience_segment)",
    "CREATE INDEX IF NOT EXISTS idx_campaigns_created_at ON campaigns(created_at)",
    "CREATE INDEX IF NOT EXISTS idx_optimizations_session_id ON optimizations(session_id)",
    "CREATE INDEX IF NOT EXISTS idx_optimizations_created_at ON optimizations(created_at)",
    "CREATE INDEX IF NOT EXISTS idx_ai_cache_key ON ai_cache(cache_key)",
]


class Row(dict):
    def __getitem__(self, key):
        if isinstance(key, int):
            return list(self.values())[key]
        return super().__getitem__(key)


class CursorResult:
    def __init__(self, rows: list[Row]) -> None:
        self._rows = rows

    def fetchone(self) -> Optional[Row]:
        return self._rows[0] if self._rows else None

    def fetchall(self) -> list[Row]:
        return self._rows


class DBConnection:
    def __init__(self, conn: Any, *, postgres: bool) -> None:
        self._conn = conn
        self._postgres = postgres

    def _adapt_sql(self, sql: str) -> str:
        if not self._postgres:
            return sql
        return sql.replace("?", "%s")

    def execute(self, sql: str, params: Params = ()) -> CursorResult:
        sql = self._adapt_sql(sql)
        if self._postgres:
            import psycopg2.extras

            cursor = self._conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            cursor.execute(sql, params or ())
            if cursor.description:
                rows = [Row(dict(row)) for row in cursor.fetchall()]
                cursor.close()
                return CursorResult(rows)
            cursor.close()
            return CursorResult([])

        cursor = self._conn.execute(sql, params or ())
        rows = [Row(dict(row)) for row in cursor.fetchall()]
        return CursorResult(rows)

    def executescript(self, sql: str) -> None:
        if self._postgres:
            for statement in SCHEMA_POSTGRES_STATEMENTS:
                self.execute(statement)
            return
        self._conn.executescript(sql)

    def commit(self) -> None:
        self._conn.commit()

    def rollback(self) -> None:
        self._conn.rollback()


def _resolve_database_path() -> str:
    db_path = Path(DATABASE_URL)
    if not db_path.is_absolute():
        db_path = (Path(__file__).resolve().parent / db_path).resolve()
    db_path.parent.mkdir(parents=True, exist_ok=True)
    return str(db_path)


def get_connection() -> DBConnection:
    if _is_postgres():
        import psycopg2

        conn = psycopg2.connect(DATABASE_URL)
        conn.autocommit = False
        return DBConnection(conn, postgres=True)

    conn = sqlite3.connect(_resolve_database_path(), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return DBConnection(conn, postgres=False)


@contextmanager
def get_db():
    conn = get_connection()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn._conn.close()


def init_db() -> None:
    with get_db() as conn:
        if _is_postgres():
            for statement in SCHEMA_POSTGRES_STATEMENTS:
                conn.execute(statement)
        else:
            conn._conn.executescript(SCHEMA_SQLITE)
