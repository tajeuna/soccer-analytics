"""Shared DuckDB connection for the API (read-only)."""
from __future__ import annotations

import os
from functools import lru_cache
from typing import Any

import duckdb

_DB_PATH = os.getenv("SOCCER_DB", "soccer.duckdb")


@lru_cache(maxsize=1)
def get_con() -> duckdb.DuckDBPyConnection:
    con = duckdb.connect(_DB_PATH, read_only=True)
    con.execute("LOAD json;")
    return con


def query(sql: str, params: list | None = None) -> list[dict[str, Any]]:
    """Execute *sql* and return list-of-dicts (no pandas dependency)."""
    con = get_con()
    rel = con.execute(sql, params or [])
    cols = [d[0] for d in rel.description]
    return [dict(zip(cols, row)) for row in rel.fetchall()]
