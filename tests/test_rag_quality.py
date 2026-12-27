
from rag.retrieval import retrieve_context


questions = [
    "What is the minimum attendance requirement?",
    "What is the university scholarship application deadline?",
    "When is the Academic Advising Office open?",
]

for question in questions:

    print("\n" + "=" * 60)
    print("Question:", question)

    results = retrieve_context(
        question=question,
        top_k=3,
        similarity_threshold=0.60,
    )

    print("Retrieved chunks:", len(results))

    for result in results:
        print(
            f"{result['similarity']:.4f} | "
            f"{result['metadata']['section']}"
        )
