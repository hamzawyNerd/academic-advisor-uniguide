from rag.document_loader import load_docx
from rag.chunking import chunk_text_with_metadata


file_path = (
    "data/sample_documents/"
    "UniGuide_Computer_Science_Student_Guide_Sample.docx"
)

text = load_docx(file_path)

chunks = chunk_text_with_metadata(text)

for chunk in chunks:
    if "75%" in chunk["text"]:
        print("Section:", chunk["section"])
        print("Text:", chunk["text"])
        print("-" * 50)