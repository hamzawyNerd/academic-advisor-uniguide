
from google.genai import types

from prompts import SYSTEM_PROMPT
from tools.gpa import calculate_gpa
from tools.university_search import search_university_docs
from llm_client import generate_model_response

import logging


logger = logging.getLogger(__name__)


TOOL_DECLARATIONS = [
    types.Tool(
        function_declarations=[
            types.FunctionDeclaration(
                name="search_university_docs",
                description=(
                    "Search university documents for verified academic "
                    "information, regulations, courses, prerequisites, "
                    "attendance requirements, and university policies."
                ),
                parameters=types.Schema(
                    type=types.Type.OBJECT,
                    properties={
                        "query": types.Schema(
                            type=types.Type.STRING,
                            description="The academic question to search for.",
                        ),
                        "top_k": types.Schema(
                            type=types.Type.INTEGER,
                            description="Maximum number of relevant results.",
                        ),
                    },
                    required=["query"],
                ),
            ),
            types.FunctionDeclaration(
                name="calculate_gpa",
                description=(
                    "Calculate a student's GPA using course grade points "
                    "and credit hours."
                ),
                parameters=types.Schema(
                    type=types.Type.OBJECT,
                    properties={
                        "courses": types.Schema(
                            type=types.Type.ARRAY,
                            description="The courses used to calculate GPA.",
                            items=types.Schema(
                                type=types.Type.OBJECT,
                                properties={
                                    "grade_points": types.Schema(
                                        type=types.Type.NUMBER,
                                        description="Grade points for the course.",
                                    ),
                                    "credits": types.Schema(
                                        type=types.Type.NUMBER,
                                        description="Credit hours for the course.",
                                    ),
                                },
                                required=["grade_points", "credits"],
                            ),
                        ),
                    },
                    required=["courses"],
                ),
            ),
        ]
    )
]


def execute_tool(name: str, arguments: dict):
    if name == "search_university_docs":
        return search_university_docs(**arguments)

    if name == "calculate_gpa":
        return calculate_gpa(**arguments)

    raise ValueError(f"Unknown tool: {name}")


def run_agent(
    messages: list[dict[str, str]],
    max_tool_calls: int = 5,
    temperature: float = 0.2,
    max_output_tokens: int = 500,
    system_prompt: str | None = None,
) -> str:
    if (
        isinstance(max_tool_calls, bool)
        or not isinstance(max_tool_calls, int)
        or max_tool_calls <= 0
    ):
        raise ValueError(
            "max_tool_calls must be a positive integer."
        )
    contents = [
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

    used_sources = []

    for _ in range(max_tool_calls):

        response = generate_model_response(
            contents=contents,
            tools=TOOL_DECLARATIONS,
            temperature=temperature,
            max_output_tokens=max_output_tokens,
            system_prompt=system_prompt or SYSTEM_PROMPT,
        )

        function_calls = response.function_calls or []

        # No tool requested: return the final answer.
        if not function_calls:

            if not response.text:
                raise ValueError("Gemini returned an empty response.")

            if used_sources:
                sources_text = "\n".join(
                    (
                        f"- {source['source']} — "
                        f"{source['section']}"
                    )
                    for source in used_sources
                )

                return (
                    f"{response.text}\n\n"
                    f"**Sources:**\n{sources_text}"
                )

            return response.text

        # Preserve Gemini's function-call response.
        if not response.candidates:
            raise ValueError(
                "Gemini returned function calls without candidates."
            )
        contents.append(response.candidates[0].content)

        function_response_parts = []

        # Execute every requested tool.
        for function_call in function_calls:

            arguments = dict(function_call.args or {})

            try:
                result = execute_tool(
                    function_call.name,
                    arguments,
                )

                if function_call.name == "search_university_docs":
                    for item in result:
                        source_info = {
                            "source": item.get("source", "Unknown"),
                            "section": item.get("section", "Unknown"),
                        }

                        if source_info not in used_sources:
                            used_sources.append(source_info)

                tool_response = {"result": result}

            except (ValueError, TypeError, FileNotFoundError) as error:
                tool_response = {"error": str(error)}

            except Exception:
                logger.exception(
                    "Unexpected error while executing tool: %s",
                    function_call.name,
                )

                tool_response = {
                    "error": (
                        "An unexpected error occurred while executing "
                        "the tool. Please try again."
                    )
                }

            function_response_parts.append(
                types.Part.from_function_response(
                    name=function_call.name,
                    response=tool_response,
                )
            )

        # Send tool results back to Gemini.
        contents.append(
            types.Content(
                role="user",
                parts=function_response_parts,
            )
        )

    raise RuntimeError("Maximum tool calls exceeded.")
