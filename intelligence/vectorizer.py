import math
from collections import Counter
from intelligence.tokenizer import Tokenizer

class TFIDVectorizer:
    def __init__(self):
        self.tokenizer = Tokenizer()
        self.vocabulary: dict[str, int] = {}
        self.idf: dict[str, float] = {}
        self.fitted = False

    def fit(self, docs: list[str]):
        tokenized_docs = (self.tokenizer.tokenize_many(docs))
        unique_tokens = set()

        for tokens in tokenized_docs:
            unique_tokens.update(tokens)

        self.vocabulary = {
            word: index 
            for index, word in enumerate(sorted(unique_tokens))
        }

        docs_frequency = Counter()

        for tokens in tokenized_docs:
            unique_doc_tokens = set(tokens)

            for token in unique_doc_tokens:
                docs_frequency[token] += 1

        number_of_docs = len(docs)

        self.idf = {}

        for word in self.vocabulary:
            frequency = docs_frequency[word]

            self.idf[word] = (
                math.log(
                    (1 + number_of_docs) / (1 + frequency)
                ) + 1
            )

        self.fitted = True

        return self

    def transform(self, text: str) -> list[float]:
        if not self.fitted:
            raise RuntimeError("Vectorizer must be fitted broski")

        tokens = self.tokenizer.tokenize(text)
        vector = [0.0] * len(self.vocabulary)

        if not tokens:
            return vector

        frequencies = Counter(tokens)

        for word, count in frequencies.items():
            if word not in self.vocabulary:
                continue

            index = self.vocabulary[word]
            term_frequency = count / len(tokens)

            vector[index] = (term_frequency * self.idf[word])

        return vector

    def transform_many(self, docs: list[str]) -> list[list[float]]:
        return[self.transform(doc) for doc in docs]

    def fit_transform(self, docs: list[str]):
        self.fit(docs)
        return self.transform_many(docs)

    def dimension(self) -> int:
        return len(self.vocabulary)

    def get_feature_names(self) -> list[str]:
        return list(self.vocabulary.keys())