"""Repeat-prevention history: SQLite store with a cooldown window.

Repeats inside the cooldown window (default 180 days) are blocked; anything
older becomes eligible again. The store is a single SQLite file (stdlib), so
a quote's last-shown timestamp survives across runs — flat JSONL could not
answer "how long ago was this shown?".

A legacy `history.jsonl` (key<TAB>author lines, no timestamps) is imported
once on first run, using the file's mtime as the shown-at estimate.
"""
from __future__ import annotations

import os
import re
import sqlite3
import time
from pathlib import Path

_HISTORY_RE = re.compile(r"[^a-z0-9]")

_SCHEMA = """
CREATE TABLE IF NOT EXISTS shown (
    key         TEXT PRIMARY KEY,
    text        TEXT,
    author      TEXT,
    source      TEXT,
    shown_at    INTEGER NOT NULL,
    times_shown INTEGER NOT NULL DEFAULT 1
);
CREATE INDEX IF NOT EXISTS idx_shown_at ON shown(shown_at);
CREATE TABLE IF NOT EXISTS meta (
    k TEXT PRIMARY KEY,
    v TEXT
);
"""


def quote_key(text: str) -> str:
    """Normalized fingerprint used to detect repeats."""
    return _HISTORY_RE.sub("", text.lower())


class History:
    """SQLite-backed repeat history with a cooldown window."""

    def __init__(self, path: str | Path, cooldown_days: int = 180) -> None:
        path = Path(path)
        self.legacy_path: Path | None = None
        if path.suffix == ".jsonl":  # tolerate old --history paths
            self.legacy_path = path
            path = path.with_suffix(".db")
        self.path = path
        self.cooldown_days = max(0, int(cooldown_days))
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(self.path)
        self.conn.executescript(_SCHEMA)
        self._migrate_jsonl()

    # -- migration -----------------------------------------------------
    def _migrate_jsonl(self) -> None:
        if self.conn.execute("SELECT 1 FROM meta WHERE k='migrated'").fetchone():
            return
        legacy = self.legacy_path or self.path.with_suffix(".jsonl")
        if not legacy.is_file():
            self.conn.execute(
                "INSERT OR REPLACE INTO meta (k, v) VALUES ('migrated', 'none')"
            )
            self.conn.commit()
            return
        shown_at = int(legacy.stat().st_mtime)
        rows = []
        try:
            with open(legacy, encoding="utf-8") as fh:
                for line in fh:
                    line = line.strip()
                    if not line:
                        continue
                    key, _, author = line.partition("\t")
                    rows.append(
                        (key, None, author or None, "legacy-import", shown_at, 1)
                    )
        except OSError:
            rows = []
        if rows:
            self.conn.executemany(
                "INSERT OR IGNORE INTO shown (key, text, author, source,"
                " shown_at, times_shown) VALUES (?, ?, ?, ?, ?, ?)",
                rows,
            )
        self.conn.execute(
            "INSERT OR REPLACE INTO meta (k, v) VALUES ('migrated', ?)",
            (str(legacy),),
        )
        self.conn.commit()

    # -- queries -------------------------------------------------------
    def fresh_keys(self) -> set[str]:
        """Keys shown within the cooldown window; these must not repeat."""
        cutoff = int(time.time()) - self.cooldown_days * 86400
        return {
            key
            for (key,) in self.conn.execute(
                "SELECT key FROM shown WHERE shown_at >= ?", (cutoff,)
            )
        }

    def stats(self) -> dict:
        now = int(time.time())
        cutoff = now - self.cooldown_days * 86400
        total = self.conn.execute("SELECT COUNT(*) FROM shown").fetchone()[0]
        fresh = self.conn.execute(
            "SELECT COUNT(*) FROM shown WHERE shown_at >= ?", (cutoff,)
        ).fetchone()[0]
        by_source = self.conn.execute(
            "SELECT COALESCE(source, 'unknown') AS src, COUNT(*) FROM shown"
            " GROUP BY src ORDER BY COUNT(*) DESC"
        ).fetchall()
        oldest_fresh = self.conn.execute(
            "SELECT MIN(shown_at) FROM shown WHERE shown_at >= ?", (cutoff,)
        ).fetchone()[0]
        next_expiry = (
            oldest_fresh + self.cooldown_days * 86400 if oldest_fresh else None
        )
        return {
            "total": total,
            "fresh": fresh,
            "cooldown_days": self.cooldown_days,
            "by_source": by_source,
            "next_expiry": next_expiry,
        }

    # -- writes --------------------------------------------------------
    def record(self, quotes: list[tuple[str, str, str]]) -> None:
        """Record shown quotes as (text, author, source) tuples."""
        now = int(time.time())
        rows = [
            (quote_key(text), text, author, source, now, 1)
            for text, author, source in quotes
        ]
        self.conn.executemany(
            "INSERT INTO shown (key, text, author, source, shown_at, times_shown)"
            " VALUES (?, ?, ?, ?, ?, ?)"
            " ON CONFLICT(key) DO UPDATE SET"
            " shown_at = excluded.shown_at, times_shown = times_shown + 1",
            rows,
        )
        self.conn.commit()

    def reset(self) -> None:
        self.conn.execute("DELETE FROM shown")
        self.conn.commit()

    def close(self) -> None:
        self.conn.close()
