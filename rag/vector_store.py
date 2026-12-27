
import json
from pathlib import Path

from rag.embeddings import cosine_similarity


class VectorStore:

    def __init__(self):
        self.documents = []

    def add(
        self,
        text: str,
        embedding: list[float],
        metadata: dict | None = None,
    ) -> None:

        if not text or not text.strip():
            raise ValueError("Text cannot be empty.")

        if not embedding:
            raise ValueError("Embedding cannot be empty.")

        if metadata is not None and not isinstance(metadata, dict):
            raise ValueError("Metadata must be a dictionary.")

        self.documents.append({
            "text": text,
            "embedding": embedding,
            "metadata": metadata or {},
        })

    def remove_by_source(self, source: str) -> int:
        """
        Remove all chunks belonging to a specific source.
        Returns the number of removed chunks.
        """

        if not source or not source.strip():
            raise ValueError("Source cannot be empty.")

        original_count = len(self.documents)

        self.documents = [
            document
            for document in self.documents
            if document.get("metadata", {}).get("source") != source
        ]

        return original_count - len(self.documents)

    def search(
        self,
        query_embedding: list[float],
        top_k: int = 3,
    ) -> list[dict]:

        if not query_embedding:
            raise ValueError("Query embedding cannot be empty.")

        if top_k <= 0:
            raise ValueError("top_k must be positive.")

        results = []

        for document in self.documents:

            similarity = cosine_similarity(
                query_embedding,
                document["embedding"],
            )

            results.append({
                "text": document["text"],
                "similarity": similarity,
                "metadata": document.get("metadata", {}),
            })

        results.sort(
            key=lambda item: item["similarity"],
            reverse=True,
        )

        return results[:top_k]

    def save(self, file_path: str) -> None:

        path = Path(file_path)
        path.parent.mkdir(parents=True, exist_ok=True)

        with path.open("w", encoding="utf-8") as file:
            json.dump(
                self.documents,
                file,
                ensure_ascii=False,
                indent=2,
            )

    @classmethod
    def load(cls, file_path: str):

        path = Path(file_path)

        with path.open("r", encoding="utf-8") as file:
            documents = json.load(file)

        if not isinstance(documents, list):
            raise ValueError("Invalid vector store format.")

        store = cls()

        for document in documents:

            if not isinstance(document, dict):
                raise ValueError("Invalid document format.")

            store.add(
                text=document["text"],
                embedding=document["embedding"],
                metadata=document.get("metadata", {}),
            )

        return store

    @classmethod
    def load_or_create(cls, file_path: str):
        """
        Load an existing vector store or create an empty one.
        """

        path = Path(file_path)

        if path.exists():
            return cls.load(file_path)

        return cls()
