
from rag.embeddings import generate_embedding
from rag.vector_store import VectorStore


def retrieve_context(
    question: str,
    store_path: str = "data/vector_store.json",
    top_k: int = 3,
    similarity_threshold: float = 0.60,
) -> list[dict]:

    if not question or not question.strip():
        raise ValueError("Question cannot be empty.")

    if top_k <= 0:
        raise ValueError("top_k must be positive.")

    if not 0 <= similarity_threshold <= 1:
        raise ValueError(
            "Similarity threshold must be between 0 and 1."
        )

    query_embedding = generate_embedding(question)

    vector_store = VectorStore.load(store_path)

    results = vector_store.search(
        query_embedding=query_embedding,
        top_k=top_k,
    )

    relevant_results = [
        result
        for result in results
        if result["similarity"] >= similarity_threshold
    ]

    return relevant_results
