from rag.retrieval import retrieve_context
from llm_client import generate_response


def answer_question(
    question: str,
    top_k: int = 3,
    conversation_history: list[dict[str, str]] | None = None,
) -> str:

    if not question or not question.strip():
        raise ValueError("Question cannot be empty.")

    # Step 1: Retrieve relevant document chunks
    results = retrieve_context(
        question=question,
        top_k=top_k,
    )

    if not results:
        return (
            "I couldn't find relevant information "
            "in the university documents."
        )

    # Step 2: Build the retrieved context
    context = "\n\n".join(
        result["text"]
        for result in results
    )

    # Step 3: Build the RAG prompt
    user_prompt = f"""
Answer the student's latest question using only
the university information provided below.

If the information is insufficient, clearly say
that you cannot find the answer in the available
university documents.

Do not invent university policies, requirements,
or information.

University Information:
{context}

Student Question:
{question}
"""

    # Step 4: Preserve previous conversation
    messages = conversation_history or []

    messages = messages + [
        {
            "role": "user",
            "content": user_prompt,
        }
    ]

    # Step 5: Generate the final response
    response = generate_response(messages)

    return response