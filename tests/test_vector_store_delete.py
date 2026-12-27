from pathlib import Path
from rag.vector_store import VectorStore


original_path = "data/vector_store.json"
test_path = "data/test_vector_store.json"

store = VectorStore.load(original_path)

removed = store.remove_by_source(
    "UniGuide_Computer_Science_Student_Guide_Sample_v2.docx"
)

store.save(test_path)

reloaded_store = VectorStore.load(test_path)

print("Removed:", removed)
print("Reloaded chunks:", len(reloaded_store.documents))

print(
    "Remaining documents:",
    sorted({
        doc["metadata"]["source"]
        for doc in reloaded_store.documents
    })
)

Path(test_path).unlink()