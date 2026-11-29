import math

def dot_product(vector_a: list[float], vector_b: list[float]) -> float:
    if len(vector_a) != len(vector_b):
        raise ValueError("Vectors must have equal dims")

    return sum(a * b for a, b in zip(vector_a, vector_b))

def magnitude(vector: list[float]) -> float:
    return math.sqrt(sum(value ** 2 for value in vector))

def normalize_vector(vector: list[float]) -> list[float]:
    length = magnitude(vector)
    if length == 0:
        return [0.0] * len(vector)

    return [value / length for value in vector]

def cosine_similarity(vector_a: list[float], vector_b: list[float]) -> float:
    product = dot_product(vector_a, vector_b)

    magnitude_a = magnitude(vector_a)
    magnitude_b = magnitude(vector_b)

    denominator = magnitude_a * magnitude_b 

    if denominator == 0:
        return 0.0

    similarity = product / denominator
    return max(-1.0, min(1.0, similarity))

def euclidean_distance(vector_a: list[float], vector_b: list[float]) -> float:
    if len(vector_a) != len(vector_b):
        raise ValueError("Vectors must have equal dimensions broski duh")

    return math.sqrt(sum((a - b) ** 2 for a, b in zip(vector_a, vector_b)))

    
