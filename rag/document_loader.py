from pathlib import Path

from docx import Document
from docx.table import Table
from docx.text.paragraph import Paragraph
from docx.oxml.text.paragraph import CT_P
from docx.oxml.table import CT_Tbl


def load_docx(file_path: str) -> str:
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"Document not found: {path}")

    if path.suffix.lower() != ".docx":
        raise ValueError("Only DOCX files are supported.")

    document = Document(path)

    content = []

    for block in document.element.body.iterchildren():

        if isinstance(block, CT_P):
            paragraph = Paragraph(block, document)
            text = paragraph.text.strip()

            if text:
                content.append(text)

        elif isinstance(block, CT_Tbl):
            table = Table(block, document)

            for row in table.rows:
                cells = [
                    cell.text.strip().replace("\n", " ")
                    for cell in row.cells
                ]

                if any(cells):
                    content.append(" | ".join(cells))

    return "\n".join(content)