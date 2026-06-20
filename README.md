# Soccer Analytics Platform

A 3-tier data platform for historical and live football data: **ingestion → transformation → API/ML**.

---

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│  TIER 1 — INGESTION                                         │
│  ingestion/connectors/   pull from sources, write raw JSON  │
│  ingestion/sinks/        pluggable sink interface           │
│                                                             │
│  Raw zone layout (local today, S3/GCS-ready):               │
│  data/raw/{source}/{entity}/ingest_date=YYYY-MM-DD/*.json   │
└────────────────────────┬────────────────────────────────────┘
                         │ exact copy of API response
┌────────────────────────▼────────────────────────────────────┐
│  TIER 2 — TRANSFORMATION (DuckDB + plain SQL)               │
│  models/staging/   unnest raw JSON → typed rows             │
│  models/marts/     fact_match, dim_team, dim_player,        │
│                    dim_competition                           │
└────────────────────────┬────────────────────────────────────┘
                         │ DuckDB tables / views
┌────────────────────────▼────────────────────────────────────┐
│  TIER 3 — SERVING                                           │
│  api/        FastAPI REST endpoints                         │
│  ml/         result prediction + sentiment scoring stubs    │
└─────────────────────────────────────────────────────────────┘
```

### Streaming readiness

Connectors write through a `Sink` interface (`ingestion/sinks/base.py`).
`LocalFileSink` is the default. To add streaming, implement `KafkaSink` or
`S3Sink` against the same interface — no connector code changes required.

---

## Quick start

```bash
# 1. Install dependencies
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# 2. Run the fixtures connector in dry-run mode (no API key needed)
python -m ingestion.connectors.fixtures --dry-run

# raw file lands at:
# data/raw/football_data_org/fixtures/ingest_date=<today>/PL_<today>.json

# 3. Build the DuckDB models
python scripts/run_models.py

# 4. Start the API
uvicorn api.main:app --reload

# API docs available at http://127.0.0.1:8000/docs
```

### With a real API key

```bash
# Copy the example env file
cp .env.example .env
# Edit .env and set FOOTBALL_DATA_API_KEY

# Pull last 7 days of Premier League fixtures
export $(cat .env | xargs)
python -m ingestion.connectors.fixtures \
    --competition PL \
    --date-from $(date -d '7 days ago' +%Y-%m-%d) \
    --date-to $(date +%Y-%m-%d)
```

---

## Tier 1 — Ingestion

| File | Purpose |
|------|---------|
| `ingestion/sinks/base.py` | `Sink` ABC + `LocalFileSink` |
| `ingestion/connectors/fixtures.py` | football-data.org v4 fixtures |
| `ingestion/samples/fixtures_sample.json` | bundled sample for dry-run |

**Connector guarantees:**
- Raw zone receives the exact JSON payload returned by the source — no transformation.
- Retries up to 4 times on 5xx / network errors with exponential backoff (2 s, 4 s, 8 s, 16 s).
- `--dry-run` flag (or missing API key) loads the bundled sample instead of hitting the network.

**Adding a new connector:** create `ingestion/connectors/<name>.py`, inject a `Sink`,
call `sink.write(payload, source=…, entity=…, ingest_date=…, filename=…)`.

---

## Tier 2 — Transformation

Models live in `models/` and follow dbt naming conventions.
They're executed by `scripts/run_models.py` directly against DuckDB (no dbt binary required).

| Model | Type | Description |
|-------|------|-------------|
| `staging/stg_fixtures` | view | Unnests raw fixture JSON, one row per match |
| `marts/fact_match` | table | Typed match facts + surrogate key + derived `result` |
| `marts/dim_team` | table | Distinct teams from fixture data |
| `marts/dim_player` | table | Placeholder until player connector exists |
| `marts/dim_competition` | table | Competition codes with country enrichment |

`fact_match` columns of note:

| Column | Type | Notes |
|--------|------|-------|
| `match_sk` | VARCHAR | `md5(source_file \|\| match_id_src)` — stable surrogate key |
| `result` | VARCHAR | `home_win` / `away_win` / `draw` derived from `score.winner` |
| `match_utc_ts` | TIMESTAMPTZ | Parsed from ISO-8601 UTC string |
| `ingest_date` | DATE | From directory partition — enables incremental processing |

---

## Tier 3 — API

FastAPI app at `api/main.py`. Reads from the DuckDB file produced by `run_models.py`.

| Endpoint | Description |
|----------|-------------|
| `GET /matches` | List matches (filter by `competition`, `result`) |
| `GET /matches/{id}` | Single match |
| `GET /teams` | All teams |
| `GET /teams/{id}` | Single team |
| `GET /teams/{id}/stats` | Aggregated W/D/L/GF/GA/points |
| `GET /competitions` | All competitions |
| `GET /competitions/{code}` | Single competition |
| `GET /health` | Liveness probe |

---

## Tier 3 — ML (placeholders)

| Module | Status | Next step |
|--------|--------|-----------|
| `ml/prediction/model.py` | Stub (equal-probability output) | Train XGBoost on `fact_match` features |
| `ml/sentiment/scorer.py` | Stub (always neutral) | Wire `cardiffnlp/twitter-roberta-base-sentiment` |

---

## Planned connectors

| Source | Entity | Notes |
|--------|--------|-------|
| football-data.org | standings, scorers | Same connector pattern |
| API-Football | live odds | Add `LiveFixtureConnector` |
| Twitter/X API v2 | tweets by match hashtag | Social media → sentiment pipeline |
| Transfermarkt scraper | player valuations | Respect robots.txt / ToS |

---

## Upgrading the warehouse

DuckDB is the default. To switch to BigQuery or Snowflake:
1. Change the connection string in `scripts/run_models.py` and `api/db.py`.
2. Adjust `read_json_auto(...)` paths in staging models to use `gs://` or `s3://` prefixes.
3. No connector or sink changes needed if using `S3Sink` / `GCSSink`.
