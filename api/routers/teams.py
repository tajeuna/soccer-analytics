from __future__ import annotations

from fastapi import APIRouter, HTTPException

from api.db import query
from api.schemas.models import Team, TeamStats

router = APIRouter(prefix="/teams", tags=["teams"])


@router.get("", response_model=list[Team])
@router.get("/", response_model=list[Team], include_in_schema=False)
def list_teams():
    return query("SELECT * FROM dim_team ORDER BY team_name")


@router.get("/{team_id}", response_model=Team)
def get_team(team_id: int):
    rows = query("SELECT * FROM dim_team WHERE team_id = ?", [team_id])
    if not rows:
        raise HTTPException(status_code=404, detail="Team not found")
    return rows[0]


@router.get("/{team_id}/stats", response_model=TeamStats)
def team_stats(team_id: int):
    sql = """
    WITH all_matches AS (
        SELECT
            home_team_id  AS team_id,
            home_team_name AS team_name,
            home_goals     AS gf,
            away_goals     AS ga,
            CASE result WHEN 'home_win' THEN 'W' WHEN 'draw' THEN 'D' ELSE 'L' END AS outcome
        FROM fact_match WHERE home_team_id = ?
        UNION ALL
        SELECT
            away_team_id,
            away_team_name,
            away_goals,
            home_goals,
            CASE result WHEN 'away_win' THEN 'W' WHEN 'draw' THEN 'D' ELSE 'L' END
        FROM fact_match WHERE away_team_id = ?
    )
    SELECT
        ? AS team_id,
        MAX(team_name)                                       AS team_name,
        COUNT(*)                                             AS matches_played,
        SUM(CASE WHEN outcome='W' THEN 1 ELSE 0 END)        AS wins,
        SUM(CASE WHEN outcome='D' THEN 1 ELSE 0 END)        AS draws,
        SUM(CASE WHEN outcome='L' THEN 1 ELSE 0 END)        AS losses,
        SUM(gf)                                              AS goals_for,
        SUM(ga)                                              AS goals_against,
        SUM(gf) - SUM(ga)                                   AS goal_diff,
        SUM(CASE WHEN outcome='W' THEN 3 WHEN outcome='D' THEN 1 ELSE 0 END) AS points
    FROM all_matches
    """
    rows = query(sql, [team_id, team_id, team_id])
    if not rows or rows[0]["team_name"] is None:
        raise HTTPException(status_code=404, detail="No match data for this team")
    return rows[0]
