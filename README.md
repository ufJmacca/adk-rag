# ADK RAG Chatbot

This project provides a Retrieval-Augmented Generation (RAG) chatbot designed to answer questions about the `adk-python` library. It uses a Streamlit graphical user interface and leverages LiteLLM for language model and embedding functionalities.

## Docker Setup

This project can be easily run using Docker, providing a consistent and isolated environment.

### Prerequisites

*   [Docker](https://docs.docker.com/get-docker/) installed on your system.

### Build and Run with Docker Compose

Docker Compose simplifies managing the application and ensures data persistence for the FAISS index and conversation history.

1.  **Ensure your `.env` file is configured** with the LiteLLM service details as described in the `litellm-plan.md`. These environment variables will be passed into the Docker container.

2.  **Start the application:**

    ```bash
    docker-compose up --build
    ```

    This command will build the image (if not already built) and start the container. The `-d` flag can be added to run in detached mode (in the background).

### Access the Application

Once the Docker container is running, access the Streamlit application in your web browser at:

[http://localhost:8501](http://localhost:8501)

---