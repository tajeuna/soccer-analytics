"""Fixtures connector — pulls match data from football-data.org (v4).

Dry-run mode (--dry-run or FOOTBALL_DATA_API_KEY unset) loads the bundled
sample file and skips all HTTP calls.
"""
from __future__ import annotations

import argparse
import json
import logging
import sys
import time
from datetime import date, datetime
from pathlib import Path
from typing import Any

import httpx

from ingestion.sinks.base import LocalFileSink, Sink

logger = logging.getLogger(__name__)

_SAMPLE_PATH = Path(__file__).parent.parent / "samples" / "fixtures_sample.json"
_BASE_URL = "https://api.football-data.org/v4"
_DEFAULT_COMPETITION = "PL"

# ---------------------------------------------------------------------------
# Retry helper
# ---------------------------------------------------------------------------

def _get_with_retry(
    client: httpx.Client,
    url: str,
    *,
    params: dict[str, Any] | None = None,
    max_attempts: int = 4,
    backoff_base: float = 2.0,
) -> dict[str, Any]:
    last_exc: Exception | None = None
    for attempt in range(1, max_attempts + 1):
        try:
            resp = client.get(url, params=params)
            resp.raise_for_status()
            return resp.json()
        except (httpx.HTTPStatusError, httpx.TransportError) as exc:
            last_exc = exc
            if isinstance(exc, httpx.HTTPStatusError) and exc.response.status_code < 500:
                raise  # 4xx — don't retry
            wait = backoff_base ** (attempt - 1)
            logger.warning("Attempt %d/%d failed (%s). Retrying in %.0fs…", attempt, max_attempts, exc, wait)
            if attempt < max_attempts:
                time.sleep(wait)
    raise RuntimeError(f"All {max_attempts} attempts failed") from last_exc


# ---------------------------------------------------------------------------
# Connector
# ---------------------------------------------------------------------------

class FixturesConnector:
    """Fetches fixtures for one competition and one date range, writes raw JSON."""

    SOURCE = "football_data_org"
    ENTITY = "fixtures"

    def __init__(
        self,
        api_key: str | None,
        sink: Sink,
        *,
        competition: str = _DEFAULT_COMPETITION,
        date_from: date | None = None,
        date_to: date | None = None,
        dry_run: bool = False,
    ) -> None:
        self._api_key = api_key
        self._sink = sink
        self._competition = competition
        self._date_from = date_from or date.today()
        self._date_to = date_to or date.today()
        self._dry_run = dry_run or not api_key

    # ------------------------------------------------------------------
    def run(self) -> str:
        ingest_date = date.today()
        payload = self._fetch()
        filename = f"{self._competition}_{ingest_date.isoformat()}.json"
        dest = self._sink.write(
            payload,
            source=self.SOURCE,
            entity=self.ENTITY,
            ingest_date=ingest_date,
            filename=filename,
        )
        logger.info("Written %d matches → %s", len(payload.get("matches", [])), dest)
        return dest

    def _fetch(self) -> dict[str, Any]:
        if self._dry_run:
            logger.info("DRY RUN — loading bundled sample from %s", _SAMPLE_PATH)
            return json.loads(_SAMPLE_PATH.read_text())

        headers = {"X-Auth-Token": self._api_key}
        params = {
            "dateFrom": self._date_from.isoformat(),
            "dateTo": self._date_to.isoformat(),
        }
        url = f"{_BASE_URL}/competitions/{self._competition}/matches"
        with httpx.Client(headers=headers, timeout=30) as client:
            return _get_with_retry(client, url, params=params)


# ---------------------------------------------------------------------------
# CLI entry point
# ---------------------------------------------------------------------------

def _parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Pull fixtures from football-data.org")
    p.add_argument("--competition", default=_DEFAULT_COMPETITION, help="Competition code (default: PL)")
    p.add_argument("--date-from", default=date.today().isoformat(), help="YYYY-MM-DD")
    p.add_argument("--date-to", default=date.today().isoformat(), help="YYYY-MM-DD")
    p.add_argument("--dry-run", action="store_true", help="Use bundled sample, skip HTTP")
    p.add_argument("--raw-dir", default="data/raw", help="Root of the raw zone")
    return p.parse_args(argv)


def main(argv: list[str] | None = None) -> None:
    import os

    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    args = _parse_args(argv)

    api_key = os.getenv("FOOTBALL_DATA_API_KEY")
    if not api_key and not args.dry_run:
        logger.warning("FOOTBALL_DATA_API_KEY not set — switching to dry-run mode")

    sink = LocalFileSink(args.raw_dir)
    connector = FixturesConnector(
        api_key=api_key,
        sink=sink,
        competition=args.competition,
        date_from=datetime.fromisoformat(args.date_from).date(),
        date_to=datetime.fromisoformat(args.date_to).date(),
        dry_run=args.dry_run,
    )
    connector.run()


if __name__ == "__main__":
    main(sys.argv[1:])
