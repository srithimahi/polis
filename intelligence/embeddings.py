from sentence_transformers import SentenceTransformer

class EmbeddingEngine:
    DEFAULT_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

    def __init__(self, model_name: str = DEFAULT_MODEL, device: str = "cpu"):
        self.model_name = model_name
        self.device = device

        self.model = None
        self.cache: dict[str, list[float]] = {}
        self.cache_hits = 0
        self.cache_misses = 0

    def load_model(self):
        if self.model is not None:
            return

        print(f"Loading embedding model: {self.model_name}")

        self.model = SentenceTransformer(self.model_name, device=self.device)
        print("Embedding model is loaded")

    def encode(self, text: str) -> list[float]:
        return self.encode_many([text])[0]

    def encode_many(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []

        self.load_model()

        missing = []
        pending = set()

        for text in texts:
            if text in self.cache:
                self.cache_hits += 1

            elif text not in pending:
                missing.append(text)
                pending.add(text)
                self.cache_misses += 1

            else:
                self.cache_hits += 1

        if missing:
            embeddings = self.model.encode(
                missing,
                batch_size=32,
                normalize_embeddings=True,
                convert_to_numpy=True,
                show_progress_bar=False
            )

            for text, vector in zip(missing, embeddings):
                self.cache[text] = vector.tolist()

        return [self.cache[text]. copy() for text in texts]

    def dimension(self) -> int:
        self.load_model()
        return int(self.model.get_sentence_embedding_dimension())

    def clear_cache(self):
        self.cache.clear()
        self.cache_hits = 0
        self.cache_misses = 0

    def statistics(self) -> dict:
        requests = self.cache_hits + self.cache_misses

        hit_rate = (self.cache_hits / requests if requests > 0 else 0.0)

        return {
            "model": self.model_name,
            "loaded": self.model is not None,
            "cached_embeddings": len(self.cache),
            "cache_hits": self.cache_hits,
            "cache_misses": self.cache_misses,
            "hit_rate": hit_rate
        }