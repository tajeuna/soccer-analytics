-- fact_match.sql
-- One row per played match. Surrogate key = md5 of source + match_id.
-- Reads directly from the raw JSON files via DuckDB's read_json_auto.

{{ config(materialized='table') }}

WITH raw AS (
    SELECT
        m->>'$.id'                              AS match_id_src,
        m->>'$.utcDate'                         AS utc_date_str,
        m->>'$.status'                          AS status,
        CAST(m->>'$.matchday' AS INTEGER)       AS matchday,
        m->>'$.stage'                           AS stage,
        m->>'$.homeTeam.id'                     AS home_team_id_src,
        m->>'$.homeTeam.name'                   AS home_team_name,
        m->>'$.awayTeam.id'                     AS away_team_id_src,
        m->>'$.awayTeam.name'                   AS away_team_name,
        CAST(m->>'$.score.fullTime.home' AS INTEGER) AS home_goals,
        CAST(m->>'$.score.fullTime.away' AS INTEGER) AS away_goals,
        m->>'$.score.winner'                    AS winner_code,
        m->>'$.score.duration'                  AS score_duration,
        competition_code,
        ingest_date,
        source_file
    FROM {{ ref('stg_fixtures') }}
),

typed AS (
    SELECT
        md5(source_file || match_id_src)                     AS match_sk,   -- surrogate key
        CAST(match_id_src AS BIGINT)                         AS match_id,
        CAST(utc_date_str AS TIMESTAMPTZ)                    AS match_utc_ts,
        CAST(utc_date_str AS DATE)                           AS match_date,
        status,
        matchday,
        stage,
        competition_code,
        CAST(home_team_id_src AS INTEGER)                    AS home_team_id,
        home_team_name,
        CAST(away_team_id_src AS INTEGER)                    AS away_team_id,
        away_team_name,
        home_goals,
        away_goals,
        CASE
            WHEN winner_code = 'HOME_TEAM' THEN 'home_win'
            WHEN winner_code = 'AWAY_TEAM' THEN 'away_win'
            WHEN winner_code = 'DRAW'      THEN 'draw'
            ELSE NULL
        END                                                  AS result,
        score_duration,
        ingest_date
    FROM raw
    WHERE status = 'FINISHED'
)

SELECT * FROM typed
