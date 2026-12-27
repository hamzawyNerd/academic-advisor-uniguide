from functools import lru_cache
import numpy as np
from google import genai

from config import (
    GEMINI_API_KEY,
    GEMINI_EMBEDDING_MODEL,
    validate_config,
)


@lru_cache(maxsize=1)
def get_embedding_client():
    validate_config()
    return genai.Client(api_key=GEMINI_API_KEY)

def generate_embedding(text: str) -> list[float]:
    if not text or not text.strip():
        raise ValueError("Text cannot be empty.")

    client = get_embedding_client()

    response = client.models.embed_content(
        model=GEMINI_EMBEDDING_MODEL,
        contents=text,
    )

    return response.embeddings[0].values

def cosine_similarity(
    vector_a: list[float],
    vector_b: list[float],
) -> float:
    if not vector_a or not vector_b:
        raise ValueError("Vectors cannot be empty.")

    if len(vector_a) != len(vector_b):
        raise ValueError("Vectors must have the same dimensions.")

    a = np.array(vector_a)
    b = np.array(vector_b)

    norm_a = np.linalg.norm(a)
    norm_b = np.linalg.norm(b)

    if norm_a == 0 or norm_b == 0:
        raise ValueError("Zero vectors are not allowed.")

    similarity = np.dot(a, b) / (norm_a * norm_b)

    return float(similarity)