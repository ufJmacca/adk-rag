# Plan for Containerizing the Streamlit RAG Application

This document outlines the steps to containerize the Streamlit RAG application using Docker, making it runnable with simple Docker commands. It also includes a plan to update the `README.md` with instructions for running the containerized application.

## Introduction

The goal is to encapsulate the Streamlit RAG application and its Python dependencies into a Docker image. This will provide a consistent and isolated environment for the application, simplifying its deployment and execution across different systems. The `faiss_index` and conversation history will be persisted using Docker volumes.

## Phase 1: Dockerfile Creation

This phase involves creating a `Dockerfile` that defines the steps to build the Docker image for the RAG application.

1.  **Create `Dockerfile`:** (DONE) Create a file named `Dockerfile` in the project root with the following content:

    ```dockerfile
    # Use a lightweight Python base image
    FROM python:3.10-slim-buster

    # Set the working directory inside the container
    WORKDIR /app

    # Copy requirements.txt and install Python dependencies
    COPY requirements.txt .
    RUN pip install --no-cache-dir -r requirements.txt

    # Copy all application files into the container
    COPY . .

    # Create a directory for conversations if it doesn't exist
    RUN mkdir -p conversations

    # Expose the port Streamlit runs on
    EXPOSE 8501

    # Create a startup script to handle ingestion and then run the app
    # This script will check if faiss_index exists and run ingest.py if not.
    COPY start.sh .
    RUN chmod +x start.sh

    # Define the command to run the application
    CMD ["./start.sh"]
    ```

2.  **Create `start.sh`:** (DONE) Create a file named `start.sh` in the project root with the following content:

    ```bash
    #!/bin/bash

    # Check if faiss_index exists. If not, run ingest.py
    if [ ! -d "faiss_index" ]; then
        echo "FAISS index not found. Running ingestion script..."
        python3 ingest.py
        echo "Ingestion complete."
    else
        echo "FAISS index found. Skipping ingestion."
    fi

    # Start the Streamlit application
    echo "Starting Streamlit application..."
    streamlit run streamlit_app.py --server.port 8501 --server.address 0.0.0.0
    ```

## Phase 2: Docker Compose (Optional but Recommended)

This phase involves creating a `docker-compose.yml` file to simplify building, running, and managing the container, especially for persisting data.

1.  **Create `docker-compose.yml`:** (DONE) Create a file named `docker-compose.yml` in the project root with the following content:

    ```yaml
    version: '3.8'

    services:
      rag-app:
        build: .
        ports:
          - "8501:8501"
        volumes:
          - ./faiss_index:/app/faiss_index # Bind mount for FAISS index
          - ./conversations:/app/conversations # Bind mount for conversations
        environment:
          # Pass through environment variables for LiteLLM configuration
          - LITELLM_BASE_URL=${LITELLM_BASE_URL}
          - LITELLM_LLM_MODEL=${LITELLM_LLM_MODEL}
          - LITELLM_EMBEDDING_MODEL=${LITELLM_EMBEDDING_MODEL}
          - LITELLM_API_KEY=${LITELLM_API_KEY}
    ```

## Phase 3: Building and Running the Docker Image

1.  **Build and Run with Docker Compose:** (SKIPPED - Already in Container)

    ```bash
    docker-compose up --build
    ```

    This command will build the image (if not already built) and start the container. The `-d` flag can be added to run in detached mode (in the background).

    Access the application in your web browser at `http://localhost:8501`.

## Phase 4: Update `README.md`

This phase involves updating the project's `README.md` file with instructions on how to run the containerized application.

1.  **Add Docker Setup Section:** Add a new section to `README.md` titled "Docker Setup" that includes:
    *   Prerequisites (Docker installed).
    *   Instructions for building and running the application using Docker Compose.
    *   Information on how to access the Streamlit app.
    *   A note about the `.env` file and the remote LiteLLM service configuration.
