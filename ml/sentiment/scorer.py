"""Social-media sentiment scoring placeholder.

Wire in a real transformer (e.g. `cardiffnlp/twitter-roberta-base-sentiment`)
when the social-media connector lands.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class SentimentResult:
    label: str          # positive | neutral | negative
    score: float        # 0–1 confidence
    text: str


class SentimentScorer:
    """Stub — returns neutral until a real model is loaded."""

    def __init__(self, model_name: str = "cardiffnlp/twitter-roberta-base-sentiment") -> None:
        self._model_name = model_name
        self._pipeline = None  # lazy-load to avoid heavy import at startup

    def _load(self) -> None:
        # Uncomment once transformers is installed:
        # from transformers import pipeline
        # self._pipeline = pipeline("sentiment-analysis", model=self._model_name)
        pass

    def score(self, text: str) -> SentimentResult:
        if self._pipeline is None:
            # TODO: call self._load() and run through pipeline
            return SentimentResult(label="neutral", score=0.5, text=text)
        raw = self._pipeline(text[:512])[0]
        label_map = {"LABEL_0": "negative", "LABEL_1": "neutral", "LABEL_2": "positive"}
        return SentimentResult(
            label=label_map.get(raw["label"], raw["label"]),
            score=raw["score"],
            text=text,
        )

    def score_batch(self, texts: list[str]) -> list[SentimentResult]:
        return [self.score(t) for t in texts]
