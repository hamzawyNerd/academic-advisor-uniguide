
from rag.retrieval import retrieve_context


def search_university_docs(
    query: str,
    top_k: int = 3,
) -> list[dict]:

    if not query or not query.strip():
        raise ValueError("Search query cannot be empty.")

    results = retrieve_context(
        question=query,
        top_k=top_k,
    )

    search_results = []

    for result in results:
        metadata = result["metadata"]

        search_results.append({
            "text": result["text"],
            "similarity": result["similarity"],
            "source": metadata.get("source", "Unknown"),
            "section": metadata.get("section", "Unknown"),
        })

    return search_results
