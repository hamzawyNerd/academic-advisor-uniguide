
from functools import lru_cache

from google import genai
from google.genai import types

from config import (
    GEMINI_API_KEY,
    GEMINI_MODEL,
    validate_config,
)
from prompts import SYSTEM_PROMPT


@lru_cache(maxsize=1)
def get_client():
    validate_config()
    return genai.Client(api_key=GEMINI_API_KEY)



def generate_model_response(
    contents,
    tools=None,
    temperature: float = 0.2,
    max_output_tokens: int = 500,
    system_prompt: str = SYSTEM_PROMPT,
):
    client = get_client()

    config = types.GenerateContentConfig(
        system_instruction=system_prompt,
        temperature=temperature,
        max_output_tokens=max_output_tokens,
        tools=tools,
    )

    return client.models.generate_content(
        model=GEMINI_MODEL,
        contents=contents,
        config=config,
    )



def generate_response(messages: list[dict[str, str]]) -> str:
    gemini_messages = [
        {
            "role": (
                "model"
                if message["role"] == "assistant"
                else message["role"]
            ),
            "parts": [{"text": message["content"]}],
        }
        for message in messages
    ]

    response = generate_model_response(gemini_messages)

    if not response.text:
        raise ValueError("Gemini returned an empty response.")

    return response.text
