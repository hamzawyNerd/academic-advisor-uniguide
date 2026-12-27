
from rag.vector_store import VectorStore


store = VectorStore.load("data/vector_store.json")

print("Total chunks:", len(store.documents))

for index, document in enumerate(store.documents, start=1):
    assert document["text"].strip()
    assert document["embedding"]
    assert isinstance(document["metadata"], dict)
    assert document["metadata"].get("source")
    assert document["metadata"].get("section")

print("All chunks have valid text, embeddings, and metadata.")
