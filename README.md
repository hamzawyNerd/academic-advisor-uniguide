# Academic Advisor UniGuide

UniGuide is a Streamlit-based academic advising chatbot powered by Google Gemini. The assistant, Emma, answers questions using uploaded university documents, calculates GPA, and keeps conversation context during a Streamlit session.

> **Demo data:** The included Northstar University student guides are fictional examples. They are not official university policies or verified academic guidance.

## Features

- Conversational academic guidance with session-scoped conversation history.
- Gemini function calling through a small custom Python agent (no agent orchestration framework).
- GPA calculation using course grade points and credit hours.
- DOCX document upload, paragraph and table extraction, and section-aware chunking.
- Gemini embeddings, cosine-similarity retrieval, a configurable similarity threshold, and displayed document/section sources.
- Knowledge-base controls to view indexed documents and remove a document's chunks.
- Adjustable response temperature, token limit, and system prompt.

## Architecture

```text
app.py
  ├── agent/       Gemini conversation loop and tool calling
  ├── tools/       GPA calculator and university-document search
  └── rag/         DOCX loading, chunking, embeddings, retrieval, and storage
```

For document questions, UniGuide embeds the user's query, retrieves the closest chunks from a local JSON vector store, and supplies results to Gemini. Returned sources identify the document and detected section. For GPA questions, the agent calls the local GPA calculator. The app keeps chat messages in Streamlit session state; it does not provide persistent user accounts or conversation storage.

The vector store is generated locally at `data/vector_store.json` when documents are indexed. It is intentionally excluded from Git; cloned installations start with an empty knowledge base and can index the supplied sample documents or the user's own DOCX files.

## Project structure

```text
academic-advisor-uniguide/
├── agent/
│   ├── __init__.py
│   ├── agent.py
│   └── conversation.py
├── data/
│   └── sample_documents/
│       ├── UniGuide_Computer_Science_Student_Guide_Sample.docx
│       └── UniGuide_Computer_Science_Student_Guide_Sample_v2.docx
├── rag/
│   ├── __init__.py
│   ├── chunking.py
│   ├── document_loader.py
│   ├── embeddings.py
│   ├── ingestion.py
│   ├── qa.py
│   ├── retrieval.py
│   └── vector_store.py
├── tests/
│   ├── test_agent.py
│   ├── test_gpa_tool.py
│   ├── test_metadata.py
│   ├── test_rag_quality.py
│   ├── test_retrieval_metadata.py
│   ├── test_vector_store_delete.py
│   └── test_vector_store_integrity.py
├── tools/
│   ├── __init__.py
│   ├── gpa.py
│   └── university_search.py
├── .vscode/
│   └── settings.json
├── .env.example
├── .gitignore
├── app.py
├── config.py
├── llm_client.py
├── prompts.py
├── requirements.txt
└── README.md
```

## Requirements

- Python 3.10 or newer.
- A Google Gemini API key and access to the configured generation and embedding models.
- Internet access for Gemini generation and embedding requests.

## Installation

Clone the repository and enter its directory:

```bash
git clone https://github.com/<YOUR_GITHUB_USERNAME>/academic-advisor-uniguide.git
cd academic-advisor-uniguide
```

Create and activate a virtual environment.

**Windows PowerShell**

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS/Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install the application and test dependencies:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Configuration

Create a private `.env` file from the example:

**Windows PowerShell**

```powershell
Copy-Item .env.example .env
```

**macOS/Linux**

```bash
cp .env.example .env
```

Set values for all three variables in `.env`:

| Variable | Purpose |
|---|---|
| `GEMINI_API_KEY` | API key used by the Gemini client. |
| `GEMINI_MODEL` | Gemini model used to generate assistant responses. |
| `GEMINI_EMBEDDING_MODEL` | Gemini model used to embed documents and search questions. |

Replace every example value with a valid value for your Google AI account. Never commit `.env` or put an API key in source code. `.env.example` contains placeholders only.

## Run the application

From the project root, with the virtual environment active and `.env` configured:

```bash
streamlit run app.py
```

Open the local URL printed by Streamlit. To try document-grounded answers:

1. Use the sidebar's **Upload University Document** control to select a DOCX file.
2. Choose **Process Document** and wait for indexing to finish.
3. Ask a question about that document. When relevant chunks are retrieved, the answer includes a **View Sources** section.

You can also ask Emma to calculate GPA by giving each course's grade points and credits. The sidebar displays indexed sources and allows you to delete a document. Documents and their generated embeddings are stored locally in `data/vector_store.json`.

## Tests

Run the test suite from the project root:

```bash
python -m pytest -v
```

Run the focused agent tests:

```bash
python -m pytest tests/test_agent.py -v
```

## Privacy and limitations

- API keys are read from `.env`; keep that file private. The repository ignores `.env` files and the generated vector store.
- Document text is sent to Google Gemini to create embeddings and answer questions. Do not index material you are not permitted to send to that service.
- The application has no authentication, multi-user access controls, or persistent chat-history store.
- DOCX is the only supported upload format. Retrieval uses section-aware chunks and cosine similarity; page-level citations are not implemented.
- Answers about university rules depend on the indexed material. The sample guides are fictional, and the GPA calculator does not validate a university's grading scale.
