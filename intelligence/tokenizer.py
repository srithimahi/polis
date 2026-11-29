import re

class Tokenizer:
    STOP_WORDS = {
        "a", "an", "the", "is", "was", "were",
        "are", "be", "been", "being", "of", "to", "in",
        "at", "on", "for", "and", "or", "but", "it", "its",
        "this", "that", "with", "as", "from", "i", "my", "me",
        "he", "she", "they", "their", "his", "her"
    }

    def __init__(self, remove_stop_words: bool = True):
        self.remove_stop_words = remove_stop_words

    def normalize(self, text: str) -> str:
        return text.lower().strip()

    def tokenize(self, text: str) -> list[str]:
        normalized = self.normalize(text)
        tokens = re.findall(r"[a-zA-Z]+|\d+(?:\.\d+)?", normalized)

        if self.remove_stop_words:
            tokens = [token for token in tokens if token not in self.STOP_WORDS]

        return tokens

    def tokenize_many(self, texts: list[str]) -> list[list[str]]:
        return [self.tokenize(text) for text in texts]

    def vocabulary(self, texts: list[str]) -> list[str]:
        vocabulary = set()
        for text in texts:
            vocabulary.update(self.tokenize(text))

        return sorted(vocabulary)