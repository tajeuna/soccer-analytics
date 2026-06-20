-- dim_team.sql
-- Distinct teams extracted from fixture home/away fields.

{{ config(materialized='table') }}

WITH teams AS (
    SELECT
        CAST(m->>'$.homeTeam.id' AS INTEGER)  AS team_id,
        m->>'$.homeTeam.name'                 AS team_name,
        m->>'$.homeTeam.shortName'            AS short_name,
        m->>'$.homeTeam.tla'                  AS tla,
        m->>'$.homeTeam.crest'                AS crest_url
    FROM {{ ref('stg_fixtures') }}

    UNION ALL

    SELECT
        CAST(m->>'$.awayTeam.id' AS INTEGER)  AS team_id,
        m->>'$.awayTeam.name'                 AS team_name,
        m->>'$.awayTeam.shortName'            AS short_name,
        m->>'$.awayTeam.tla'                  AS tla,
        m->>'$.awayTeam.crest'                AS crest_url
    FROM {{ ref('stg_fixtures') }}
),

deduped AS (
    SELECT DISTINCT ON (team_id)
        md5(CAST(team_id AS VARCHAR))         AS team_sk,
        team_id,
        team_name,
        short_name,
        tla,
        crest_url
    FROM teams
    ORDER BY team_id
)

SELECT * FROM deduped
