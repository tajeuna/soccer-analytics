"""Lightweight SQL model runner — renders Jinja stubs and executes against DuckDB.

Usage:
    python scripts/run_models.py [--raw-dir data/raw] [--db soccer.duckdb]
"""
from __future__ import annotations

import argparse
import logging
import os
import re
import sys
from pathlib import Path

import duckdb

logger = logging.getLogger(__name__)

# Execution order (topological sort by dependency)
MODEL_ORDER = [
    "staging/stg_fixtures.sql",
    "marts/dim_competition.sql",
    "marts/dim_team.sql",
    "marts/dim_player.sql",
    "marts/fact_match.sql",
]

_REF_RE = re.compile(r"\{\{\s*ref\('([^']+)'\)\s*\}\}")
_RAW_DIR_RE = re.compile(r"\{\{\s*RAW_DIR\s*\}\}")
_CONFIG_RE = re.compile(r"\{\{[^}]*config[^}]*\}\}", re.DOTALL)


def _render(sql: str, raw_dir: str) -> tuple[str, str]:
    """Return (materialization_type, rendered_sql)."""
    mat = "view"
    m = re.search(r"materialized\s*=\s*'(\w+)'", sql)
    if m:
        mat = m.group(1)

    sql = _CONFIG_RE.sub("", sql)
    sql = _RAW_DIR_RE.sub(os.environ.get("RAW_DIR", raw_dir), sql)
    # ref() → just the table name (already created in same session)
    sql = _REF_RE.sub(lambda m: m.group(1), sql)
    return mat, sql.strip()


def run(db_path: str = "soccer.duckdb", raw_dir: str = "data/raw") -> None:
    models_dir = Path(__file__).parent.parent / "models"
    con = duckdb.connect(db_path)
    con.execute("LOAD json;")

    for rel_path in MODEL_ORDER:
        path = models_dir / rel_path
        name = path.stem
        raw_sql = path.read_text()
        mat, sql = _render(raw_sql, raw_dir)

        logger.info("Running %s (materialized=%s)", name, mat)
        if mat == "view":
            con.execute(f"CREATE OR REPLACE VIEW {name} AS {sql}")
        else:
            con.execute(f"CREATE OR REPLACE TABLE {name} AS {sql}")

        count = con.execute(f"SELECT COUNT(*) FROM {name}").fetchone()[0]
        logger.info("  → %d rows", count)

    con.close()
    logger.info("Done. Database written to %s", db_path)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    p = argparse.ArgumentParser(description="Run SQL models against DuckDB")
    p.add_argument("--db", default="soccer.duckdb")
    p.add_argument("--raw-dir", default="data/raw")
    args = p.parse_args()
    run(db_path=args.db, raw_dir=args.raw_dir)


if __name__ == "__main__":
    main()
