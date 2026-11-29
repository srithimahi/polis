
import math

from agents.episodic_memory import Episode
from intelligence.tokenizer import Tokenizer
from intelligence.vectorizer import TFIDVectorizer

from intelligence.similarity import (
    dot_product,
    magnitude,
    normalize_vector,
    cosine_similarity,
    euclidean_distance
)

from intelligence.scoring import (
    ScoringWeights,
    MemoryScorer
)

from intelligence.retrieval import MemoryRetriever


def test_tokenizer():
    tokenizer = Tokenizer()

    tokens = tokenizer.tokenize(
        "Pluto found FOOD near the lake!"
    )

    assert tokens == [
        "pluto", "found", "food", "near", "lake"
    ]

    assert tokenizer.tokenize("") == []

    print("PASS: Tokenizer")


def test_vectorizer():
    docs = [
        "Pluto found food",
        "Pluto ate food",
        "Pluto recovered energy"
    ]

    vectorizer = TFIDVectorizer()

    vectors = vectorizer.fit_transform(docs)

    assert len(vectors) == 3
    assert vectorizer.dimension() == 6

    assert all(
        len(vector) == 6
        for vector in vectors
    )

    unknown = vectorizer.transform("spaceship")

    assert all(
        value == 0
        for value in unknown
    )

    assert (
        vectorizer.idf["pluto"]
        < vectorizer.idf["energy"]
    )

    print("PASS: TF-IDF vectorizer")


def test_similarity():
    assert dot_product([1, 2], [3, 4]) == 11
    assert magnitude([3, 4]) == 5

    assert math.isclose(
        cosine_similarity([1, 0], [1, 0]),
        1.0
    )

    assert cosine_similarity([1, 0], [0, 1]) == 0.0
    assert cosine_similarity([1, 0], [-1, 0]) == -1.0
    assert cosine_similarity([0, 0], [1, 0]) == 0.0

    assert euclidean_distance([0, 0], [3, 4]) == 5.0

    normalized = normalize_vector([3, 4])

    assert math.isclose(
        magnitude(normalized),
        1.0
    )

    print("PASS: Vector mathematics")


def test_scoring():
    scorer = MemoryScorer()

    recent = scorer.recency_score(
        memory_tick=90,
        current_tick=100
    )

    old = scorer.recency_score(
        memory_tick=10,
        current_tick=100
    )

    assert recent > old

    scores = scorer.score(
        memory_tick=100,
        current_tick=100,
        importance=1.0,
        relevance=1.0
    )

    assert math.isclose(scores.total, 1.0)

    print("PASS: Memory scoring")


def test_retrieval():
    episodes = [
        Episode(
            tick=10,
            event="eat",
            description="Pluto discovered and ate food.",
            location=(3, 5),
            importance=0.7
        ),
        Episode(
            tick=20,
            event="rest",
            description="Pluto rested to recover energy.",
            location=(4, 5),
            importance=0.4
        ),
        Episode(
            tick=30,
            event="explore",
            description="Pluto explored the northern region.",
            location=(6, 5),
            importance=0.3
        ),
        Episode(
            tick=40,
            event="eat",
            description="Pluto ate food and reduced hunger.",
            location=(8, 5),
            importance=0.8
        )
    ]

    retriever = MemoryRetriever()
    retriever.build_index(episodes)

    results = retriever.retrieve(
        query="food eat hunger",
        current_tick=50,
        top_k=2
    )

    assert len(results) == 2
    assert results[0].episode.event == "eat"
    assert results[0].rank == 1

    assert (
        results[0].scores.total
        >= results[1].scores.total
    )

    print("\nRetrieved memories:")

    for result in results:
        print(
            f"{result.rank}. "
            f"{result.episode.description}"
        )

        print(
            f"   Total: {result.scores.total:.4f}"
        )

    event_results = retriever.search_by_event(
        event="eat",
        current_tick=50
    )

    assert len(event_results) == 2

    print("\nPASS: Memory retrieval")


def test_relevance_only():
    weights = ScoringWeights(
        recency=0.0,
        importance=0.0,
        relevance=1.0
    )

    scorer = MemoryScorer(weights=weights)
    retriever = MemoryRetriever(scorer)

    retriever.build_index([
        Episode(
            10,
            "eat",
            "Found food and reduced hunger",
            (1, 1),
            0.3
        ),
        Episode(
            99,
            "rest",
            "Recovered energy",
            (2, 2),
            1.0
        )
    ])

    results = retriever.retrieve(
        query="food hunger",
        current_tick=100,
        top_k=1
    )

    assert results[0].episode.event == "eat"

    print("PASS: Relevance-only retrieval")


def test_empty_index():
    retriever = MemoryRetriever()

    retriever.build_index([])

    results = retriever.retrieve(
        "food",
        current_tick=100
    )

    assert results == []

    print("PASS: Empty index")


def run_all_tests():
    test_tokenizer()
    test_vectorizer()
    test_similarity()
    test_scoring()
    test_retrieval()
    test_relevance_only()
    test_empty_index()

    print("\nALL INTELLIGENCE TESTS PASSED!")


if __name__ == "__main__":
    run_all_tests()
