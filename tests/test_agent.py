
import pytest
from types import SimpleNamespace

from agent.agent import execute_tool, run_agent


def test_execute_gpa_tool():
    result = execute_tool(
        "calculate_gpa",
        {
            "courses": [
                {"grade_points": 3.7, "credits": 3},
                {"grade_points": 3.0, "credits": 3},
            ]
        },
    )

    assert result == 3.35


def test_execute_university_search_tool(monkeypatch):

    def fake_search(query, top_k=3):
        return [
            {
                "text": "Minimum attendance is 75%.",
                "similarity": 0.8,
                "source": "student_guide.docx",
                "section": "Attendance Policy",
            }
        ]

    monkeypatch.setattr(
        "agent.agent.search_university_docs",
        fake_search,
    )

    result = execute_tool(
        "search_university_docs",
        {"query": "What is the attendance requirement?"},
    )

    assert len(result) == 1
    assert result[0]["text"] == "Minimum attendance is 75%."


def test_execute_unknown_tool():

    with pytest.raises(ValueError, match="Unknown tool"):
        execute_tool("unknown_tool", {})


def test_run_agent_returns_direct_response(monkeypatch):

    class FakeResponse:
        function_calls = []
        text = "Hello! How can I help you?"

    def fake_generate_model_response(**kwargs):
        return FakeResponse()

    monkeypatch.setattr(
        "agent.agent.generate_model_response",
        fake_generate_model_response,
    )

    result = run_agent(
        messages=[
            {
                "role": "user",
                "content": "Hello",
            }
        ]
    )

    assert result == "Hello! How can I help you?"


def test_run_agent_executes_gpa_tool(monkeypatch):

    responses = [
        SimpleNamespace(
            function_calls=[
                SimpleNamespace(
                    name="calculate_gpa",
                    args={
                        "courses": [
                            {"grade_points": 3.7, "credits": 3},
                            {"grade_points": 3.0, "credits": 3},
                        ]
                    },
                )
            ],
            text=None,
            candidates=[
                SimpleNamespace(
                    content="fake function call content"
                )
            ],
        ),
        SimpleNamespace(
            function_calls=[],
            text="Your GPA is 3.35.",
        ),
    ]

    call_count = 0

    def fake_generate_model_response(**kwargs):
        nonlocal call_count

        response = responses[call_count]
        call_count += 1

        if call_count == 2:
            assert len(kwargs["contents"]) == 3

        return response

    monkeypatch.setattr(
        "agent.agent.generate_model_response",
        fake_generate_model_response,
    )

    result = run_agent(
        messages=[
            {
                "role": "user",
                "content": "Calculate my GPA.",
            }
        ]
    )

    assert result == "Your GPA is 3.35."
    assert call_count == 2


def test_run_agent_executes_search_tool(monkeypatch):

    responses = [
        SimpleNamespace(
            function_calls=[
                SimpleNamespace(
                    name="search_university_docs",
                    args={
                        "query": "What is the minimum attendance?"
                    },
                )
            ],
            text=None,
            candidates=[
                SimpleNamespace(
                    content="fake function call content"
                )
            ],
        ),
        SimpleNamespace(
            function_calls=[],
            text="The minimum attendance requirement is 75%.",
        ),
    ]

    call_count = 0

    def fake_generate_model_response(**kwargs):
        nonlocal call_count

        response = responses[call_count]
        call_count += 1

        return response

    def fake_search(query, top_k=3):
        return [
            {
                "text": "Students must attend at least 75% of lectures.",
                "similarity": 0.8,
                "source": "student_guide.docx",
                "section": "Attendance Policy",
            }
        ]

    monkeypatch.setattr(
        "agent.agent.generate_model_response",
        fake_generate_model_response,
    )

    monkeypatch.setattr(
        "agent.agent.search_university_docs",
        fake_search,
    )

    result = run_agent(
        messages=[
            {
                "role": "user",
                "content": "What is the minimum attendance?",
            }
        ]
    )

    assert "75%" in result
    assert "student_guide.docx" in result
    assert "Attendance Policy" in result
    assert call_count == 2



def test_run_agent_handles_tool_error(monkeypatch):

    responses = [
        SimpleNamespace(
            function_calls=[
                SimpleNamespace(
                    name="calculate_gpa",
                    args={"courses": []},
                )
            ],
            text=None,
            candidates=[
                SimpleNamespace(
                    content="fake function call content"
                )
            ],
        ),
        SimpleNamespace(
            function_calls=[],
            text="Please provide at least one course to calculate your GPA.",
        ),
    ]

    call_count = 0

    def fake_generate_model_response(**kwargs):
        nonlocal call_count

        response = responses[call_count]
        call_count += 1

        if call_count == 2:
            function_response = kwargs["contents"][-1]

            assert (
                function_response.parts[0].function_response.response
                == {"error": "Courses list cannot be empty."}
            )

        return response

    monkeypatch.setattr(
        "agent.agent.generate_model_response",
        fake_generate_model_response,
    )

    result = run_agent(
        messages=[
            {
                "role": "user",
                "content": "Calculate my GPA with no courses.",
            }
        ]
    )

    assert "Please provide" in result
    assert call_count == 2



def test_run_agent_stops_after_max_tool_calls(monkeypatch):

    fake_response = SimpleNamespace(
        function_calls=[
            SimpleNamespace(
                name="calculate_gpa",
                args={
                    "courses": [
                        {"grade_points": 3.7, "credits": 3},
                        {"grade_points": 3.0, "credits": 3},
                    ]
                },
            )
        ],
        text=None,
        candidates=[
            SimpleNamespace(
                content="fake function call content"
            )
        ],
    )

    call_count = 0

    def fake_generate_model_response(**kwargs):
        nonlocal call_count
        call_count += 1
        return fake_response

    monkeypatch.setattr(
        "agent.agent.generate_model_response",
        fake_generate_model_response,
    )

    with pytest.raises(
        RuntimeError,
        match="Maximum tool calls exceeded",
    ):
        run_agent(
            messages=[
                {
                    "role": "user",
                    "content": "Calculate my GPA.",
                }
            ],
            max_tool_calls=1,
        )

    assert call_count == 1


@pytest.mark.parametrize(
    "invalid_value",
    [0, -1, 2.5, True, "5"],
)
def test_run_agent_rejects_invalid_max_tool_calls(invalid_value):

    with pytest.raises(
        ValueError,
        match="max_tool_calls must be a positive integer",
    ):
        run_agent(
            messages=[
                {
                    "role": "user",
                    "content": "Hello",
                }
            ],
            max_tool_calls=invalid_value,
        )

def test_run_agent_rejects_missing_candidates(monkeypatch):

    fake_response = SimpleNamespace(
        function_calls=[
            SimpleNamespace(
                name="calculate_gpa",
                args={
                    "courses": [
                        {"grade_points": 3.7, "credits": 3},
                    ]
                },
            )
        ],
        text=None,
        candidates=[],
    )

    def fake_generate_model_response(**kwargs):
        return fake_response

    monkeypatch.setattr(
        "agent.agent.generate_model_response",
        fake_generate_model_response,
    )

    with pytest.raises(
        ValueError,
        match="Gemini returned function calls without candidates",
    ):
        run_agent(
            messages=[
                {
                    "role": "user",
                    "content": "Calculate my GPA.",
                }
            ]
        )


def test_run_agent_handles_unexpected_tool_error(
    monkeypatch,
    caplog,
):

    responses = [
        SimpleNamespace(
            function_calls=[
                SimpleNamespace(
                    name="calculate_gpa",
                    args={
                        "courses": [
                            {"grade_points": 3.7, "credits": 3}
                        ]
                    },
                )
            ],
            text=None,
            candidates=[
                SimpleNamespace(
                    content="fake function call content"
                )
            ],
        ),
        SimpleNamespace(
            function_calls=[],
            text="Sorry, something went wrong. Please try again.",
        ),
    ]

    call_count = 0

    def fake_generate_model_response(**kwargs):
        nonlocal call_count

        response = responses[call_count]
        call_count += 1

        if call_count == 2:
            function_response = kwargs["contents"][-1]

            assert (
                function_response.parts[0].function_response.response
                == {
                    "error": (
                        "An unexpected error occurred while "
                        "executing the tool. Please try again."
                    )
                }
            )

        return response

    def fake_execute_tool(name, arguments):
        raise RuntimeError("Secret internal error.")

    monkeypatch.setattr(
        "agent.agent.generate_model_response",
        fake_generate_model_response,
    )

    monkeypatch.setattr(
        "agent.agent.execute_tool",
        fake_execute_tool,
    )

    result = run_agent(
        messages=[
            {
                "role": "user",
                "content": "Calculate my GPA.",
            }
        ]
    )

    assert "Sorry" in result
    assert call_count == 2

    # Verify that the actual error was logged.
    assert "Secret internal error." in caplog.text

    # Verify that internal details were not sent to Gemini.
    assert "Secret internal error." not in result