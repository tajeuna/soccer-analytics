from __future__ import annotations

from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel


class Team(BaseModel):
    team_sk: str
    team_id: int
    team_name: str
    short_name: Optional[str]
    tla: Optional[str]
    crest_url: Optional[str]


class Competition(BaseModel):
    competition_sk: str
    competition_code: str
    competition_name: str
    country: str


class Match(BaseModel):
    match_sk: str
    match_id: int
    match_date: date
    match_utc_ts: datetime
    competition_code: str
    matchday: Optional[int]
    stage: Optional[str]
    home_team_id: int
    home_team_name: str
    away_team_id: int
    away_team_name: str
    home_goals: Optional[int]
    away_goals: Optional[int]
    result: Optional[str]   # home_win | away_win | draw
    ingest_date: date


class TeamStats(BaseModel):
    team_id: int
    team_name: str
    matches_played: int
    wins: int
    draws: int
    losses: int
    goals_for: int
    goals_against: int
    goal_diff: int
    points: int
