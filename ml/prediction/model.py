"""Match result prediction placeholder.

Replace the stub below with a real model (XGBoost / LightGBM / neural net).
The interface — predict(features) → dict — stays stable.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Literal


@dataclass
class MatchFeatures:
    home_team_id: int
    away_team_id: int
    competition_code: str
    matchday: int
    home_recent_form: list[str]   # last-5 results e.g. ["W","D","L","W","W"]
    away_recent_form: list[str]


Result = Literal["home_win", "draw", "away_win"]


class MatchPredictor:
    """Stub — always predicts home_win with equal probability until trained."""

    def fit(self, X, y) -> None:  # noqa: N803
        raise NotImplementedError("Train a real model and save weights to ml/prediction/weights/")

    def predict(self, features: MatchFeatures) -> dict[Result, float]:
        # TODO: load weights, build feature vector, return real probabilities
        return {"home_win": 0.333, "draw": 0.333, "away_win": 0.334}
