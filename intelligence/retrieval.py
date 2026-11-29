
from dataclasses import dataclass

from agents.episodic_memory import Episode
from intelligence.vectorizer import TFIDVectorizer
from intelligence.similarity import cosine_similarity
from intelligence.scoring import MemoryScorer, ScoreBreakdown


@dataclass
class RetrievalResult:
    episode: Episode
    scores: ScoreBreakdown
    rank: int = 0


class MemoryRetriever:
    def __init__(self, scorer: MemoryScorer | None = None):
        self.vectorizer = TFIDVectorizer()

        self.scorer = (
            scorer if scorer is not None
            else MemoryScorer()
        )

        self.episodes: list[Episode] = []
        self.vectors: list[list[float]] = []
        self.indexed = False

    def episode_to_text(self, episode: Episode) -> str:
        event = episode.event.replace("_", " ")
        return f"{event} {episode.description}"

    def build_index(self, episodes: list[Episode]):
        self.episodes = list(episodes)

        if not self.episodes:
            self.vectors = []
            self.indexed = False
            return

        documents = [
            self.episode_to_text(episode)
            for episode in self.episodes
        ]

        self.vectors = self.vectorizer.fit_transform(documents)
        self.indexed = True

    def retrieve(
        self,
        query: str,
        current_tick: int,
        top_k: int = 5,
        minimum_score: float = 0.0
    ) -> list[RetrievalResult]:

        if not self.indexed or top_k <= 0:
            return []

        query_vector = self.vectorizer.transform(query)

        results = []

        for episode, vector in zip(self.episodes, self.vectors):

            relevance = cosine_similarity(
                query_vector,
                vector
            )

            scores = self.scorer.score(
                memory_tick=episode.tick,
                current_tick=current_tick,
                importance=episode.importance,
                relevance=relevance
            )

            if scores.total < minimum_score:
                continue

            result = RetrievalResult(
                episode=episode,
                scores=scores
            )

            results.append(result)

        results.sort(
            key=lambda result: (
                result.scores.total,
                result.episode.tick
            ),
            reverse=True
        )

        selected = results[:top_k]

        for rank, result in enumerate(selected, start=1):
            result.rank = rank

        return selected

    def search_by_event(
        self,
        event: str,
        current_tick: int,
        top_k: int = 5
    ) -> list[RetrievalResult]:

        if top_k <= 0:
            return []

        results = []

        for episode in self.episodes:

            if episode.event != event:
                continue

            scores = self.scorer.score(
                memory_tick=episode.tick,
                current_tick=current_tick,
                importance=episode.importance,
                relevance=1.0
            )

            results.append(
                RetrievalResult(
                    episode=episode,
                    scores=scores
                )
            )

        results.sort(
            key=lambda result: (
                result.scores.total,
                result.episode.tick
            ),
            reverse=True
        )

        selected = results[:top_k]

        for rank, result in enumerate(selected, start=1):
            result.rank = rank

        return selected

    def statistics(self) -> dict:
        return {
            "indexed": self.indexed,
            "memory_count": len(self.episodes),
            "vector_count": len(self.vectors),
            "dimensions": (
                self.vectorizer.dimension()
                if self.indexed else 0
            )
        }
