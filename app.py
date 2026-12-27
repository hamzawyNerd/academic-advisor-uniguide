
import os
import tempfile
from collections import Counter

import streamlit as st
from google.genai import errors

from agent.agent import run_agent
from prompts import SYSTEM_PROMPT
from rag.ingestion import ingest_document
from rag.vector_store import VectorStore

import logging
import os
import tempfile


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)

logger = logging.getLogger(__name__)

VECTOR_STORE_PATH = "data/vector_store.json"


st.set_page_config(
    page_title="UniGuide",
    page_icon="🎓",
    layout="centered",
)


st.title("🎓 UniGuide")
st.caption("Your Academic Advisor — Emma")


# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []

if "pending_message" not in st.session_state:
    st.session_state.pending_message = None


# Sidebar settings
with st.sidebar:
    st.title("Conversation")

    if st.button("➕ New Conversation", use_container_width=True):
        st.session_state.messages = []
        st.session_state.pending_message = None
        st.rerun()

    temperature = st.slider(
        "Temperature",
        min_value=0.0,
        max_value=1.0,
        value=0.2,
        step=0.1,
        help="Controls how creative or deterministic Emma's responses are.",
    )

    max_output_tokens = st.slider(
        "Max Output Tokens",
        min_value=100,
        max_value=2000,
        value=500,
        step=100,
        help="Controls the maximum length of Emma's response.",
    )

    system_prompt = st.text_area(
        "System Prompt",
        value=SYSTEM_PROMPT,
        height=250,
        help="Customize Emma's behavior and instructions.",
    )

    # Knowledge Base
    st.divider()
    st.subheader("Knowledge Base")

    uploaded_file = st.file_uploader(
        "Upload University Document",
        type=["docx"],
        help="Upload a university guide in DOCX format.",
    )

    if uploaded_file is not None:
        st.success(f"Selected: {uploaded_file.name}")

        if st.button(
            "Process Document",
            use_container_width=True,
        ):
            temp_path = None

            try:
                with tempfile.NamedTemporaryFile(
                    suffix=".docx",
                    delete=False,
                ) as temp_file:
                    temp_file.write(uploaded_file.getvalue())
                    temp_path = temp_file.name

                with st.spinner(
                    "Extracting text and generating embeddings..."
                ):
                    ingest_document(
                        file_path=temp_path,
                        store_path=VECTOR_STORE_PATH,
                        source_name=uploaded_file.name,
                    )

                st.success(
                    "Document processed successfully!"
                )

                st.rerun()

            except Exception:
                logger.exception(
                    "Document processing failed for file: %s",
                    uploaded_file.name,
                )

                st.error(
                    "Document processing failed. "
                    "Please check the document and try again."
                )

            finally:
                if temp_path and os.path.exists(temp_path):
                    os.remove(temp_path)

    # Display all indexed documents
    st.divider()
    st.subheader("Indexed Documents")

    try:
        vector_store = VectorStore.load_or_create(
            VECTOR_STORE_PATH
        )

        source_counts = Counter(
            document.get("metadata", {}).get(
                "source",
                "Unknown",
            )
            for document in vector_store.documents
        )

        total_chunks = len(vector_store.documents)

        if source_counts:
            st.metric(
                "Total Documents",
                len(source_counts),
            )

            st.metric(
                "Total Chunks",
                total_chunks,
            )

            for source, chunk_count in sorted(
                source_counts.items()
            ):
                with st.expander(source):
                    st.write(f"Chunks: {chunk_count}")

                    if st.button(
                        "🗑️ Delete Document",
                        key=f"delete_{source}",
                        use_container_width=True,
                    ):
                        try:
                            removed_chunks = (
                                vector_store.remove_by_source(source)
                            )

                            vector_store.save(
                                VECTOR_STORE_PATH
                            )

                            st.success(
                                f"Document deleted. "
                                f"{removed_chunks} chunks removed."
                            )

                            st.rerun()

                        except Exception:
                            logger.exception(
                                "Could not delete document: %s",
                                source,
                            )

                            st.error(
                                "Could not delete the document. Please try again."
                            )

        else:
            st.info(
                "No documents have been indexed yet."
            )

    except Exception:
        logger.exception(
            "Could not load the knowledge base."
        )

        st.error(
            "Could not load the knowledge base. "
            "Please try again later."
        )


# Display conversation history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# Receive user input
user_input = st.chat_input(
    "Ask Emma about your academic journey..."
)

retry_clicked = False

if st.session_state.pending_message is not None:
    retry_clicked = st.button("Retry last message")


# Handle a new message
if user_input:
    user_message = {
        "role": "user",
        "content": user_input,
    }

    st.session_state.messages.append(user_message)
    st.session_state.pending_message = user_message

    with st.chat_message("user"):
        st.markdown(user_input)


# Generate response
if user_input or retry_clicked:
    try:
        with st.chat_message("assistant"):
            with st.spinner("Emma is thinking..."):

                assistant_response = run_agent(
                    messages=st.session_state.messages,
                    temperature=temperature,
                    max_output_tokens=max_output_tokens,
                    system_prompt=system_prompt,
                )

            # Separate answer from sources
            if "**Sources:**" in assistant_response:
                answer, sources = assistant_response.split(
                    "**Sources:**",
                    maxsplit=1,
                )

                st.markdown(answer)

                with st.expander("View Sources"):
                    st.markdown(sources)

            else:
                st.markdown(assistant_response)

        # Save the complete response in conversation history
        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": assistant_response,
            }
        )

        st.session_state.pending_message = None

    except errors.APIError as e:
        if e.code == 503:
            st.error(
                "Emma is temporarily unavailable. "
                "Please try again in a moment."
            )

        elif e.code == 429:
            st.warning(
                "Request limit reached. "
                "Please try again later."
            )

        elif e.code in (401, 403):
            st.error(
                "Authentication error. "
                "Please check the API configuration."
            )

        else:
            st.error(
                f"Gemini API error ({e.code}). "
                "Please try again."
            )

    except Exception:
        logger.exception(
            "Unexpected error while generating assistant response."
        )

        st.error(
            "Something went wrong while generating the response. "
            "Please try again."
        )
