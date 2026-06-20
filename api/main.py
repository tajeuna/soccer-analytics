"""Soccer Analytics API — FastAPI application entry point."""
from __future__ import annotations

from fastapi import FastAPI

from api.routers import competitions, matches, teams

app = FastAPI(
    title="Soccer Analytics API",
    description="Exposes entities and aggregates built from historical + live football data.",
    version="0.1.0",
)

app.include_router(teams.router)
app.include_router(matches.router)
app.include_router(competitions.router)


@app.get("/health")
def health():
    return {"status": "ok"}
