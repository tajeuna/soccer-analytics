-- dim_player.sql
-- Placeholder — populated once a player/squad connector is added.
-- Reads from stg_players when available; returns empty schema until then.

{{ config(materialized='table') }}

SELECT
    CAST(NULL AS VARCHAR)   AS player_sk,
    CAST(NULL AS INTEGER)   AS player_id,
    CAST(NULL AS VARCHAR)   AS full_name,
    CAST(NULL AS VARCHAR)   AS position,
    CAST(NULL AS VARCHAR)   AS nationality,
    CAST(NULL AS DATE)      AS date_of_birth,
    CAST(NULL AS INTEGER)   AS team_id
WHERE 1 = 0
