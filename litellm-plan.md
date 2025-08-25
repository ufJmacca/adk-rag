# Plan to Replace Ollama with LiteLLM

This document outlines the plan to replace direct Ollama integration with LiteLLM for both Language Model (LLM) and embedding functionalities. This approach leverages a remote LiteLLM service and manages model configurations via an `.env` file.

## Introduction

LiteLLM acts as a universal API for various LLMs and can also proxy embedding models. By connecting to a remote LiteLLM service, we can centralize model management and simplify our application's interaction with different AI providers. Model names and the LiteLLM service URL will be configured using environment variables for easy modification.

## Phase 1: Environment Setup and Dependencies (DONE)

This phase focuses on updating the Python environment and installing necessary libraries.

1.  **Update `requirements.txt`:** (DONE)
    *   Remove `langchain-community` (as `LiteLLM` and `LiteLLMEmbeddings` are part of `langchain-litellm` or directly available).
    *   Add `langchain-litellm`.
    *   Add `python-dotenv` (for `.env` file management).

    ```
    langchain
    langchain-litellm
    faiss-cpu
    streamlit
    python-dotenv
    ```

2.  **Install dependencies:** (DONE) Install all required packages by running:

    ```bash
    pip install -r requirements.txt
    ```

3.  **Create `.env` file:** (USER ACTION REQUIRED) Create a `.env` file in your project root with the following variables. Replace the placeholder values with your actual LiteLLM service URL, model names, and API key. I cannot perform this step as I do not have access to your specific LiteLLM service details.

    ```
    LITELLM_BASE_URL="http://your-remote-litellm-service:port"
    LITELLM_LLM_MODEL="ollama/gpt-oss:20b" # Example for Ollama proxied via LiteLLM
    LITELLM_EMBEDDING_MODEL="ollama/nomic-embed-text" # Example for Ollama proxied via LiteLLM
    LITELLM_API_KEY="your_api_key_if_required"
    ```

## Phase 2: Data Ingestion and Vectorization (SKIPPED - LiteLLM Service Required)

**Note:** This phase, specifically running `ingest.py`, requires the LiteLLM service to be running and accessible at the configured `LITELLM_BASE_URL` to generate embeddings.

This phase involves updating the `ingest.py` script to use `LiteLLMEmbeddings`.

1.  **Update `ingest.py`:** (DONE - Code Updated)
    *   Import `load_dotenv` from `dotenv` and call `load_dotenv()` at the beginning of the script.
    *   Replace `OllamaEmbeddings` with `LiteLLMEmbeddings` from `langchain_community.embeddings`.
    *   Configure `LiteLLMEmbeddings` using `os.getenv("LITELLM_BASE_URL")` for `litellm_api_base` and `os.getenv("LITELLM_EMBEDDING_MODEL")` for `model_name`.
    *   Pass `api_key=os.getenv("LITELLM_API_KEY")` if your LiteLLM service requires an API key.

2.  **Re-run Ingestion:** (SKIPPED - LiteLLM Service Required) Execute the `ingest.py` script to re-create the vector store with embeddings generated via LiteLLM.

    ```bash
    python3 ingest.py
    ```

## Phase 3: Update Streamlit Application (`streamlit_app.py`) (DONE)

This phase details updating the `streamlit_app.py` to use LiteLLM for both LLM and embeddings.

1.  **Update `streamlit_app.py`:** (DONE - Code Updated) (DONE - Code Updated)
    *   Import `load_dotenv` from `dotenv` and call `load_dotenv()` at the beginning of the script.
    *   Replace `OllamaEmbeddings` with `LiteLLMEmbeddings` and configure it using environment variables.
    *   Replace `Ollama` LLM with `LiteLLM` from `langchain_community.llms`.
    *   Configure `LiteLLM` LLM using `os.getenv("LITELLM_BASE_URL")` for `litellm_api_base`, `os.getenv("LITELLM_LLM_MODEL")` for `model_name`, and `api_key=os.getenv("LITELLM_API_KEY")`.
    *   Ensure all relevant imports are updated.

## Phase 4: Execution and Testing (SKIPPED - LiteLLM Service Required)

**Note:** All execution steps in this phase (running `ingest.py` and `streamlit_app.py`) require the LiteLLM service to be running and accessible at the configured `LITELLM_BASE_URL` to function correctly.

This final phase describes how to run and test the updated Streamlit application.

1.  **Ensure LiteLLM Service is Running:** (USER ACTION REQUIRED) Verify that your remote LiteLLM service is accessible at the configured `LITELLM_BASE_URL`.

2.  **Run Ingestion:** (SKIPPED - LiteLLM Service Required) (If not already done) Execute the `ingest.py` script to create the `faiss_index`.

    ```bash
    python3 ingest.py
    ```

3.  **Run the Streamlit App:** (SKIPPED - LiteLLM Service Required) Execute the following command in your terminal to start the Streamlit application:

    ```bash
    streamlit run streamlit_app.py
    ```

4.  **Test with Sample Questions:** (SKIPPED - LiteLLM Service Required) Access the application in your web browser (usually at `http://localhost:8501`) and test it with questions of varying complexity.
