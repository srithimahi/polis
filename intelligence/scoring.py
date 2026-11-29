import math
from dataclasses import dataclass


@dataclass
class ScoringWeights:
    recency: float = 0.25
    importance: float = 0.25
    relevance: float = 0.50

    def __post_init__(self):
        values = [
            self.recency,
            self.importance,
            self.relevance
        ]

        if any(
            not math.isfinite(v) or v < 0
            for v in values
        ):
            raise ValueError(
                "Weights must be finite and nonnegative."
            )

        total = sum(values)

        if total <= 0:
            raise ValueError(
                "Scoring weights cannot all be zero."
            )

        self.recency /= total
        self.importance /= total
        self.relevance /= total


@dataclass
class ScoreBreakdown:
    recency: float
    importance: float
    relevance: float
    total: float


class MemoryScorer:
    def __init__(
        self,
        weights: ScoringWeights | None = None,
        decay_rate: float = 0.005
    ):
        self.weights = (
            weights if weights is not None
            else ScoringWeights()
        )

        if not math.isfinite(decay_rate) or decay_rate < 0:
            raise ValueError(
                "Decay rate must be finite and nonnegative."
            )

        self.decay_rate = decay_rate

    def recency_score(
        self,
        memory_tick: int,
        current_tick: int
    ) -> float:

        age = max(0, current_tick - memory_tick)

        return math.exp(-self.decay_rate * age)

    def importance_score(self, importance: float) -> float:
        return max(0.0, min(1.0, importance))

    def score(
        self,
        memory_tick: int,
        current_tick: int,
        importance: float,
        relevance: float
    ) -> ScoreBreakdown:

        recency = self.recency_score(
            memory_tick,
            current_tick
        )

        importance = self.importance_score(importance)
        relevance = max(0.0, min(1.0, relevance))

        total = (
            self.weights.recency * recency
            + self.weights.importance * importance
            + self.weights.relevance * relevance
        )

        return ScoreBreakdown(
            recency=recency,
            importance=importance,
            relevance=relevance,
            total=total
        )