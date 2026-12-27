
import re


def chunk_text(
    text: str,
    chunk_size: int = 1000,
    overlap: int = 150,
) -> list[str]:

    if not text or not text.strip():
        raise ValueError("Text cannot be empty.")

    if chunk_size <= 0:
        raise ValueError("Chunk size must be positive.")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError(
            "Overlap must be non-negative and smaller than chunk size."
        )

    lines = text.splitlines()
    chunks = []
    current_chunk = []

    for line in lines:
        line = line.strip()

        if not line:
            continue

        current_text = "\n".join(current_chunk)

        if (
            current_chunk
            and len(current_text) + len(line) + 1 > chunk_size
        ):
            chunks.append(current_text)

            overlap_text = (
                current_text[-overlap:] if overlap else ""
            )

            current_chunk = (
                [overlap_text] if overlap_text else []
            )

        current_chunk.append(line)

    if current_chunk:
        chunks.append("\n".join(current_chunk))

    return chunks


def chunk_text_with_metadata(
    text: str,
    chunk_size: int = 1000,
    overlap: int = 150,
) -> list[dict]:

    if not text or not text.strip():
        raise ValueError("Text cannot be empty.")

    if chunk_size <= 0:
        raise ValueError("Chunk size must be positive.")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError(
            "Overlap must be non-negative and smaller than chunk size."
        )

    sections = []
    current_section = "General"
    current_lines = []

    for line in text.splitlines():
        line = line.strip()

        if not line:
            continue

        if re.match(r"^\d+\.\s+", line):
            if current_lines:
                sections.append({
                    "section": current_section,
                    "text": "\n".join(current_lines),
                })

            current_section = line
            current_lines = [line]

        else:
            current_lines.append(line)

    if current_lines:
        sections.append({
            "section": current_section,
            "text": "\n".join(current_lines),
        })

    chunks = []

    for section in sections:
        section_chunks = chunk_text(
            section["text"],
            chunk_size=chunk_size,
            overlap=overlap,
        )

        for chunk in section_chunks:
            chunks.append({
                "text": chunk,
                "section": section["section"],
            })

    return chunks
