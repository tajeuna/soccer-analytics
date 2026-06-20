"""Sink interface — swap LocalFileSink for KafkaSink / S3Sink without touching connectors."""
from __future__ import annotations

import abc
import json
from datetime import date
from pathlib import Path
from typing import Any


class Sink(abc.ABC):
    @abc.abstractmethod
    def write(
        self,
        payload: Any,
        *,
        source: str,
        entity: str,
        ingest_date: date,
        filename: str,
    ) -> str:
        """Persist *payload* and return a URI / path string."""


class LocalFileSink(Sink):
    """Writes raw JSON payloads to  data/raw/{source}/{entity}/ingest_date=YYYY-MM-DD/."""

    def __init__(self, base_dir: str | Path = "data/raw") -> None:
        self._base = Path(base_dir)

    def write(
        self,
        payload: Any,
        *,
        source: str,
        entity: str,
        ingest_date: date,
        filename: str,
    ) -> str:
        partition = f"ingest_date={ingest_date.isoformat()}"
        dest = self._base / source / entity / partition / filename
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(json.dumps(payload, ensure_ascii=False, indent=2))
        return str(dest)
