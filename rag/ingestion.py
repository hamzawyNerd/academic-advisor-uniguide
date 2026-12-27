
from pathlib import Path

from rag.document_loader import load_docx
from rag.chunking import chunk_text_with_metadata
from rag.embeddings import generate_embedding
from rag.vector_store import VectorStore


def ingest_document(
    file_path: str,
    store_path: str = "data/vector_store.json",
    source_name: str | None = None,
) -> VectorStore:

    document_text = load_docx(file_path)

    chunks = chunk_text_with_metadata(document_text)

    source = source_name or Path(file_path).name

    # Load existing vector store or create a new one
    vector_store = VectorStore.load_or_create(store_path)

    # Remove old chunks belonging to this document
    # to avoid duplicates when re-uploading it
    vector_store.remove_by_source(source)

    # Generate embeddings and add new chunks
    for chunk in chunks:

        embedding = generate_embedding(chunk["text"])

        metadata = {
            "source": source,
            "section": chunk["section"],
        }

        vector_store.add(
            text=chunk["text"],
            embedding=embedding,
            metadata=metadata,
        )

    # Save all documents
    vector_store.save(store_path)

    return vector_store
