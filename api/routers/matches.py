from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, HTTPException, Query

from api.db import query
from api.schemas.models import Match

router = APIRouter(prefix="/matches", tags=["matches"])


@router.get("", response_model=list[Match])
@router.get("/", response_model=list[Match], include_in_schema=False)
def list_matches(
    competition: Optional[str] = Query(None),
    result: Optional[str] = Query(None, description="home_win | away_win | draw"),
    limit: int = Query(50, le=500),
    offset: int = 0,
):
    where_clauses = []
    params: list = []
    if competition:
        where_clauses.append("competition_code = ?")
        params.append(competition)
    if result:
        where_clauses.append("result = ?")
        params.append(result)
    where = ("WHERE " + " AND ".join(where_clauses)) if where_clauses else ""
    params += [limit, offset]
    return query(
        f"SELECT * FROM fact_match {where} ORDER BY match_utc_ts DESC LIMIT ? OFFSET ?",
        params,
    )


@router.get("/{match_id}", response_model=Match)
def get_match(match_id: int):
    rows = query("SELECT * FROM fact_match WHERE match_id = ?", [match_id])
    if not rows:
        raise HTTPException(status_code=404, detail="Match not found")
    return rows[0]
