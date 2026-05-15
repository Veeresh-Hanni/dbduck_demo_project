"""Time helpers for SQL-friendly timestamps."""

from __future__ import annotations

from datetime import datetime


def utc_sql_timestamp() -> str:
    return datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
