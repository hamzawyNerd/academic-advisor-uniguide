
def create_message(role: str, content: str) -> dict:
    if role not in ("system", "user", "assistant"):
        raise ValueError("Invalid message role.")

    if not isinstance(content, str) or not content.strip():
        raise ValueError("Message content cannot be empty.")

    return {
        "role": role,
        "content": content,
    }


def add_message(
    conversation: list[dict],
    role: str,
    content: str,
) -> None:
    message = create_message(role, content)
    conversation.append(message)


def get_conversation_history(
    conversation: list[dict],
) -> list[dict]:
    return conversation.copy()


def clear_conversation(
    conversation: list[dict],
) -> list[dict]:
    conversation.clear()
    return conversation
