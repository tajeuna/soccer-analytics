from __future__ import annotations

from fastapi import APIRouter, HTTPException

from api.db import query
from api.schemas.models import Competition

router = APIRouter(prefix="/competitions", tags=["competitions"])


@router.get("", response_model=list[Competition])
@router.get("/", response_model=list[Competition], include_in_schema=False)
def list_competitions():
    return query("SELECT * FROM dim_competition ORDER BY competition_name")


@router.get("/{code}", response_model=Competition)
def get_competition(code: str):
    rows = query(
        "SELECT * FROM dim_competition WHERE competition_code = ?", [code.upper()]
    )
    if not rows:
        raise HTTPException(status_code=404, detail="Competition not found")
    return rows[0]
