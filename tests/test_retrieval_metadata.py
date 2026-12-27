
from rag.retrieval import retrieve_context


results = retrieve_context(
    question="What is the minimum attendance requirement?",
    top_k=3,
)

for index, result in enumerate(results, start=1):
    print(f"\nResult {index}")
    print("Similarity:", round(result["similarity"], 4))
    print("Source:", result["metadata"]["source"])
    print("Section:", result["metadata"]["section"])
    print("Text:", result["text"][:200])
