-- stg_fixtures.sql
-- Unnests raw fixture JSON files from the raw zone into one row per match.
-- Uses DuckDB's JSON functions + glob to scan all partitions.

{{ config(materialized='view') }}

WITH files AS (
    SELECT
        *,
        -- extract partition date from directory path
        regexp_extract(filename, 'ingest_date=(\d{4}-\d{2}-\d{2})', 1) AS ingest_date,
        filename AS source_file
    FROM read_json_auto(
        '{{ RAW_DIR }}/football_data_org/fixtures/ingest_date=*/*.json',
        union_by_name = true,
        filename = true
    )
),

unnested AS (
    SELECT
        UNNEST(matches)                                        AS m,
        competition->>'$.code'                                AS competition_code,
        CAST(ingest_date AS DATE)                             AS ingest_date,
        source_file
    FROM files
)

SELECT * FROM unnested
