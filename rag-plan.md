# Plan for Building a RAG Application for adk-python

This document outlines the plan to create a Retrieval-Augmented Generation (RAG) application using the parsed data from the `adk-python` project, stored in `parsed_data.jsonl`.

## Introduction

The goal is to build a command-line chatbot that can answer user questions about the `adk-python` library. The chatbot will use a RAG pipeline to retrieve relevant information from the parsed project files and generate accurate, context-aware answers.

## Phase 1: Environment and Dependencies

This phase focuses on setting up the Python environment and installing the necessary libraries.

1.  **Ollama Setup:** (DONE) Ensure you have access to your Ollama instance at `http://192.168.0.32:11434/` and that the model `gpt-oss:20b` is available.

2.  **Create a `requirements.txt` file** (DONE) with the following content:

    ```
    langchain
    langchain-community
    faiss-cpu
    ```

3.  **Install the dependencies** (DONE) by running the following command:

    ```bash
    pip install -r requirements.txt
    ```

## Phase 2: Data Ingestion and Vectorization (DONE)

This phase covers loading the parsed data and creating a searchable vector store.

1.  **Create a script `ingest.py`** that will perform the following steps:
2.  **Load Data:** Read the `parsed_data.jsonl` file line by line.
3.  **Create Documents:** For each JSON object, create a `langchain.docstore.document.Document` object. The `page_content` will be the `content` from the JSON, and the `metadata` will be the `metadata` object from the JSON.
4.  **Choose Embedding Model:** Use the `OllamaEmbeddings` class from `langchain_community.embeddings`. Configure it to use the `nomic-embed-text` model and connect to your Ollama instance:
    ```python
    from langchain_community.embeddings import OllamaEmbeddings
    
    embeddings = OllamaEmbeddings(
        base_url="http://192.168.0.32:11434",
        model="nomic-embed-text"
    )
    ```
5.  **Add Prefixes to Documents:** Before embedding, prepend a task-specific prefix to each document's content. For creating a searchable index, the prefix is `search_document: `.
6.  **Create and Save Vector Store:** Use the `FAISS` vector store from `langchain_community.vectorstores`. Create the store from the modified documents and the `OllamaEmbeddings` model. Save the created vector store to a local file named `faiss_index` for later use.

## Phase 3: Building the RAG Chain (DONE)

This phase details the creation of the core RAG logic in a file named `rag_app.py`.

1.  **Load Vector Store:** Load the `faiss_index` from disk.
2.  **Instantiate LLM:** Use the `Ollama` class from `langchain_community.llms`. Configure it to connect to your remote Ollama instance by providing the `base_url` and `model` parameters, like this:
    ```python
    from langchain_community.llms import Ollama
    
    llm = Ollama(
        base_url="http://192.168.0.32:11434",
        model="gpt-oss:20b"
    )
    ```
3.  **Create Retriever:** Create a retriever from the loaded FAISS vector store using the `as_retriever()` method.
4.  **Create Prompt Template:** Design a prompt template that instructs the LLM on how to use the retrieved context. The template will look something like this:

    ```python
    template = """
    You are a helpful assistant for the adk-python library. Use the following pieces of context to answer the question at the end. If you don't know the answer, just say that you don't know, don't try to make up an answer.

    Context: {context}

    Question: {question}

    Helpful Answer:
    """
    ```

5.  **Assemble the Chain:** Use the LangChain Expression Language (LCEL) to create a chain. A key detail is that the user's question must be prefixed with `search_query: ` before being sent to the retriever. The chain will look like this:
    
    ```python
    from langchain_core.runnables import RunnablePassthrough
    from langchain_core.prompts import ChatPromptTemplate
    from langchain_core.output_parsers import StrOutputParser

    # ... (retriever and llm setup)

    prompt = ChatPromptTemplate.from_template(template) # using template from previous step

    rag_chain = (
        {"context": (lambda x: "search_query: " + x["question"]) | retriever, "question": RunnablePassthrough()}
        | prompt
        | llm
        | StrOutputParser()
    )
    ```
    This chain takes a dictionary with a "question" key, prefixes it for the retriever, passes the original question and the retrieved context to the prompt, sends it to the LLM, and parses the final output.

## Phase 4: Application Interface (DONE)

This phase involves creating the user-facing part of the application within `rag_app.py`.

1.  **Command-Line Interface:** Create a simple `while` loop that continuously prompts the user for a question.
2.  **User Input:** Read the user's question from the command line.
3.  **Invoke Chain:** Invoke the RAG chain with the user's question.
4.  **Print Answer:** Print the generated answer to the console.

## Phase 5: Execution and Testing (DONE)

**Note on Deprecation Warnings:** You may see `LangChainDeprecationWarning` messages when running the scripts. These indicate that some classes or functions you are using have newer versions available in different packages (e.g., `langchain-ollama`). While the current code should still function, you might consider updating your dependencies for future compatibility and to use the latest features.

This final phase describes how to run and test the application.

1.  **Run Ingestion:** Execute the `ingest.py` script first to create the vector store.

    ```bash
    python3 ingest.py
    ```

2.  **Run the App:** (CANNOT BE EXECUTED IN THIS ENVIRONMENT) Execute the `rag_app.py` script to start the chatbot. This step requires an interactive terminal.

    ```bash
    python3 rag_app.py
    ```

3.  **Test with Sample Questions:** Test the application with questions of varying complexity, such as:
    *   "How do I create a simple agent?"
    *   "What is the purpose of the `roll_die` function in the hello_world sample?"
    *   "Explain the `adk-python` project architecture."
