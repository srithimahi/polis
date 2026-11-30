import math
from intelligence.embeddings import EmbeddingEngine
from intelligence.similarity import (
    cosine_similarity,
    magnitude,
    dot_product
)

def run_all_tests():
    engine = EmbeddingEngine()
    print("\n====test 1 dimens====")

    vector = engine.encode("Pluto discovered food")
    assert len(vector) == 384
    assert engine.dimension() == 384

    print("PASS: embedding dimens")

    print("\n====test 2 normalization====")

    length = magnitude(vector)
    print("Vector magnitude: ", length)
    assert math.isclose(length, 1.0, abs_tol=1e-5)
    print("PASS: vector normalization")

    print("\n====test 3 similarity====")

    sentences = [
        "I am extremely hungry",
        "I am starving",
        "The sky is blue"
    ]

    vectors = engine.encode_many(sentences)

    related = cosine_similarity(vectors[0], vectors[1])
    unrelated = cosine_similarity(vectors[0], vectors[2])

    print("Related similarity: ", related)
    print("Unrelated similarity: ", unrelated)

    assert related > unrelated

    print("PASS: similarity")

    print("\n====test 4 identical embeddings")

    similarity = cosine_similarity(vectors[0], vectors[0])
    assert math.isclose(similarity, 1.0, abs_tol=1e-5)

    print("PASS: identical similarity")

    print("\n====test 5 cache")

    before = engine.statistics()
    engine.encode("I am starving")
    after = engine.statistics()

    assert(after["cache_hits"] == before["cache_hits"] + 1)
    assert(after["cache_misses"] == before["cache_misses"])

    print("PASS: cache")

    print("\n====test 6 encoding====")

    batch = engine.encode_many([
        "Pluto ate food",
        "Pluto explored the world",
        "Pluto recovered energy"
    ])

    assert len(batch) == 3
    assert all(len(vector) == 384 for vector in batch)

    print("PASS: encoding")

    print("\n====test 7 dot product====")

    cosine = cosine_similarity(batch[0], batch[1])
    product = dot_product(batch[0], batch[1])

    assert math.isclose(cosine, product, abs_tol=1e-5)

    print("PASS: dot product")

    print("\n====stats====")

    for key, value in engine.statistics().items():
        print(f"{key}: {value}")

    print("\nAll tests passed")

if __name__ == "__main__":
    run_all_tests()