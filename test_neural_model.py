from sentence_transformers import SentenceTransformer

model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2", device="cpu")
sentences = [
    "Pluto is starving",
    "Pluto needs nourishment",
    "Pluto is exhausted",
    "Pluto discovered a lake"
]

embeddings = model.encode(sentences, normalize_embeddings=True)

print("Embedding shape: ", embeddings.shape)
print("\nFirst 10 vector components")
print(embeddings[0][:10])

print("\nSimilarity matrix:")
print(model.similarity(embeddings, embeddings))