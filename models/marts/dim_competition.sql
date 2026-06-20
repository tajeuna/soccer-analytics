-- dim_competition.sql
-- One row per competition code seen across all ingested fixture files.

{{ config(materialized='table') }}

WITH comps AS (
    SELECT DISTINCT
        competition_code,
        -- enrich with static lookup for well-known codes
        CASE competition_code
            WHEN 'PL'   THEN 'Premier League'
            WHEN 'PD'   THEN 'La Liga'
            WHEN 'BL1'  THEN 'Bundesliga'
            WHEN 'SA'   THEN 'Serie A'
            WHEN 'FL1'  THEN 'Ligue 1'
            WHEN 'CL'   THEN 'UEFA Champions League'
            WHEN 'EL'   THEN 'UEFA Europa League'
            ELSE competition_code
        END                                          AS competition_name,
        CASE competition_code
            WHEN 'PL'  THEN 'England'
            WHEN 'PD'  THEN 'Spain'
            WHEN 'BL1' THEN 'Germany'
            WHEN 'SA'  THEN 'Italy'
            WHEN 'FL1' THEN 'France'
            ELSE 'International'
        END                                          AS country
    FROM {{ ref('stg_fixtures') }}
)

SELECT
    md5(competition_code)   AS competition_sk,
    competition_code,
    competition_name,
    country
FROM comps
