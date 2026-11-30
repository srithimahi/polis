from dataclasses import dataclass
from agents.episodic_memory import Episode
from intelligence.embeddings import EmbeddingEngine
from intelligence.retrieval import (MemoryRetriever, RetrievalResult)
from intelligence.scoring import MemoryScorer
from intelligence.similarity import cosine_similarity

@dataclass
class HybridRetrievalResult(RetrievalResult):
    lexical_similarity: float = 0.0
    neural_similarity: float = 0.0
    hybrid_similarity: float = 0.0

class HybridMemoryRetriever(MemoryRetriever):
    def __init__(
            self,
            scorer: MemoryScorer | None = None,
            neural_weight: float = 0.7,
            embedding_engine: EmbeddingEngine | None = None
    ):
        super().__init__(scorer)

        if not 0.0 <= neural_weight <= 1.0:
            raise ValueError("Neural weight must be between 0 and 1")

        self.neural_weight = neural_weight
        self.lexical_weight = 1.0 - neural_weight

        self.embedding_engine = (
            embedding_engine if embedding_engine is not None else EmbeddingEngine()
        )

        self.neural_vectors: list[list[float]] = []

    def build_index(self, episodes: list[Episode]):
        super().build_index(episodes)

        self.neural_vectors = []

        if not self.episodes:
            return

        documents = [self.episode_to_text(episode) for episode in self.episodes]
        self.neural_vectors = (self.embedding_engine.encode_many(documents))

    def retrieve(self, query: str, current_tick: int, top_k: int = 5, minimum_score: float = 0.0) -> list[HybridRetrievalResult]:
        if not self.indexed or top_k <= 0:
            return []

        lexical_query = self.vectorizer.transform(query)
        neural_query = self.embedding_engine.encode(query)
        results = []

        for episode, lexical_vector, neural_vector in zip(self.episodes, self.vectors, self.neural_vectors):
            lexical_similarity = cosine_similarity(lexical_query, lexical_vector)
            neural_similarity = cosine_similarity(neural_query, neural_vector)
            neural_similarity = max(0.0, min(1.0, neural_similarity))

            hybrid_similarity = (self.lexical_weight * lexical_similarity + self.neural_weight * neural_similarity)
            scores = self.scorer.score(memory_tick=episode.tick, current_tick=current_tick, importance=episode.importance, relevance=hybrid_similarity)
            if scores.total < minimum_score:
                continue

            results.append(
                HybridRetrievalResult(
                    episode=episode,
                    scores=scores,
                    lexical_similarity=lexical_similarity,
                    neural_similarity=neural_similarity,
                    hybrid_similarity=hybrid_similarity
                )
            )

        results.sort(
            key=lambda result: (result.scores.total, result.episode.tick),
            reverse=True
        )

        selected = results[:top_k]

        for rank, result in enumerate(selected, start=1):
            result.rank = rank

        return selected

    def statistics(self) -> dict:
        stats = super().statistics()

        stats.update({
            "neural_vectors": len(self.neural_vectors),
            "neural_weight": self.neural_weight,
            "lexical_weight": self.lexical_weight,
            "embedding_cache": (self.embedding_engine.statistics())
        })

        return stats