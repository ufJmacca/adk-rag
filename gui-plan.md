# Plan for Building a RAG Application with Streamlit GUI

This document outlines the plan to create a Retrieval-Augmented Generation (RAG) application with a graphical user interface (GUI) using Streamlit, leveraging the parsed data from the `adk-python` project, stored in `parsed_data.jsonl`.

## Introduction

The goal is to build an interactive, user-friendly chatbot for `adk-python` users. This chatbot will utilize a RAG pipeline to retrieve relevant information from the parsed project files and present accurate, context-aware answers through a Streamlit web interface.

## Phase 1: Environment Setup and Dependencies

This phase focuses on setting up the Python environment and installing the necessary libraries for the Streamlit application.

1.  **Update `requirements.txt`:** (DONE) Add `streamlit` to the existing `requirements.txt` file.

    ```
    langchain
    langchain-community
    faiss-cpu
    streamlit
    ```

2.  **Install dependencies:** (DONE) Install all required packages by running:

    ```bash
    pip install -r requirements.txt
    ```

## Phase 2: Data Ingestion and Vectorization (No Change) (DONE)

This phase remains the same as outlined in the `rag-plan.md`. The `ingest.py` script will continue to be used to load the parsed data, create documents, generate embeddings using `OllamaEmbeddings` with `nomic-embed-text`, add the `search_document: ` prefix, and create and save the FAISS vector store to `faiss_index`.

## Phase 3: Building the Streamlit Application (`streamlit_app.py`) (DONE)

This phase details the creation of the core Streamlit application that will host the RAG chain.

1.  **Create `streamlit_app.py`:** Create a new Python script named `streamlit_app.py`.
2.  **Import Libraries:** Import necessary libraries: `streamlit`, `langchain_community.vectorstores`, `langchain_community.embeddings`, `langchain_community.llms`, `langchain_core.prompts`, `langchain_core.runnables`, `langchain_core.output_parsers`.
3.  **Load Vector Store:** Load the `faiss_index` from disk using `FAISS.load_local()`.
4.  **Instantiate LLM:** Instantiate the `Ollama` LLM as configured in `rag-plan.md` (using `base_url="http://192.168.0.32:11434"` and `model="gpt-oss:20b"`).
5.  **Create Retriever:** Create a retriever from the loaded FAISS vector store using `as_retriever()`.
6.  **Create Prompt Template:** Define the same prompt template as in `rag-plan.md`.
7.  **Assemble the Chain:** Assemble the RAG chain using LangChain Expression Language (LCEL), ensuring the `search_query: ` prefixing logic is applied to the user's question before it's sent to the retriever.
8.  **Session Management:** Implement conversation persistence using local JSON files.
    *   **Storage Directory:** Create a `conversations/` directory to store conversation history.
    *   **Session ID:** Generate a unique session ID (e.g., using `uuid.uuid4()`) for each new conversation.
    *   **Save Conversation:** After each turn, append the user's question and the LLM's response to a list in `st.session_state`. Periodically (e.g., after each turn or when the user explicitly saves), save this list to a JSON file named after the session ID in the `conversations/` directory.
    *   **Load Conversation:** Provide options to load a previous conversation by its session ID, populating `st.session_state` with the loaded history.
9.  **Streamlit UI:**
    *   Set the application title: `st.title("adk-python RAG Chatbot")`.
    *   **Conversation Controls:** Add UI elements for "New Chat" and "Load Chat" (e.g., a dropdown of existing session IDs or a text input for a session ID). Display the current session ID.
    *   Initialize chat history in `st.session_state` (or load from a selected session).
    *   Display past messages from history.
    *   Create a text input for the user's question: `st.chat_input("Ask a question about adk-python...")`.
    *   When a user enters a question:
        *   Add the user's message to chat history.
        *   Invoke the RAG chain with the user's question.
        *   Stream the LLM's response and add it to chat history.

## Phase 4: Execution and Testing

This final phase describes how to run and test the Streamlit application.

1.  **Run Ingestion:** (DONE) Ensure the `ingest.py` script has been executed to create the `faiss_index` before running the Streamlit app.

    ```bash
    python3 ingest.py
    ```

2.  **Run the Streamlit App:** (DONE) Execute the following command in your terminal to start the Streamlit application:

    ```bash
    streamlit run streamlit_app.py
    ```

3.  **Test with Sample Questions:** (DONE) Access the application in your web browser (usually at `http://localhost:8501`) and test it with questions of varying complexity, such as:
    *   "How do I create a simple agent?"
    *   "What is the purpose of the `roll_die` function in the hello_world sample?"
    *   "Explain the `adk-python` project architecture."
