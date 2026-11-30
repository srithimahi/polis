from agents.episodic_memory import Episode
from intelligence.retrieval import MemoryRetriever
from intelligence.hybrid_retrieval import (HybridMemoryRetriever)
from intelligence.embeddings import EmbeddingEngine
from intelligence.scoring import (ScoringWeights, MemoryScorer)

episodes = [
    Episode(
        10,
        "eat",
        "Pluto consumed berries to reduce hunger",
        (3, 5),
        0.7
    ),
    Episode(
        20,
        "rest",
        "Pluto rested and recovered energy",
        (4, 5),
        0.5
    ),
    Episode(
        30,
        "explore",
        "Pluto discovered unfamiliar northerm terrain",
        (6, 7),
        0.4
    ),
    Episode(
        40,
        "damage",
        "Pluto suffered damage because of starvation",
        (7, 8),
        0.9
    ),
    Episode(
        50,
        "eat",
        "Pluto found nourishment near the lake",
        (8, 9),
        0.8
    ),
    Episode(
        60,
        "rest",
        "Pluto became exhausted and stopped moving",
        (9, 10),
        0.6
    ),
    Episode(
        70,
        "explore",
        "Pluto navigated towards an unexplored region",
        (10, 11),
        0.4
    )
]

weights = ScoringWeights(recency=0.0, importance=0.0, relevance=1.0)
scorer = MemoryScorer(weights=weights)

embedding_engine = EmbeddingEngine()
lexical = MemoryRetriever(scorer)

hybrid = HybridMemoryRetriever(scorer=scorer, neural_weight=0.7, embedding_engine=embedding_engine)
neural = HybridMemoryRetriever(scorer=scorer, neural_weight=1.0, embedding_engine=embedding_engine)

lexical.build_index(episodes)
hybrid.build_index(episodes)
neural.build_index(episodes)

def compare(query):
    print("\n" + "=" * 70)
    print("Query: ", query)
    print("=" * 70)

    retrievers = [
        ("TF-IDF", lexical),
        ("NEURAL", neural),
        ("HYBRID", hybrid)
    ]

    for name, retriever in retrievers:
        print(f"\n--- {name} ---")
        results = retriever.retrieve(query=query, current_tick=100, top_k=3)

        for result in results:
            print(
                f"{result.rank} "
                f"{result.episode.description}"
            )

            print(f"   Score: {result.scores.total:.4f}")

            if hasattr(result, "neural_similarity"):
                print(
                    f"   Lexical: "
                    f"{result.lexical_similarity:.4f}"
                )

                print(
                    f"    Neural: "
                    f"{result.neural_similarity:.4f}"
                )

if __name__ == "__main__":
    compare("Pluto needs food")
    compare("Pluto is famished")
    compare("Pluto wants to discover new places")

    results = hybrid.retrieve("Pluto needs food", current_tick=100, top_k=3)
    assert len(results) == 3
    assert all(0.0 <= result.hybrid_similarity <= 1.0 for result in results)
    assert all(results[i].scores.total >= results[i+1].scores.total for i in range(len(results) - 1))

    print("\nHybrid retrieval structural tests passed")
    print("\nShared embedding cache: ")
    print(embedding_engine.statistics())