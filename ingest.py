
import json
import os
from dotenv import load_dotenv
from langchain_community.embeddings import LiteLLMEmbeddings
from langchain_community.vectorstores import FAISS
from langchain.docstore.document import Document

def main():
    load_dotenv() # Load environment variables from .env file

    LITELLM_BASE_URL = os.getenv("LITELLM_BASE_URL")
    LITELLM_EMBEDDING_MODEL = os.getenv("LITELLM_EMBEDDING_MODEL")
    LITELLM_API_KEY = os.getenv("LITELLM_API_KEY")

    print("Starting data ingestion...")
    
    # Load the parsed data
    with open("parsed_data.jsonl", "r") as f:
        data = [json.loads(line) for line in f]

    print(f"Loaded {len(data)} chunks from parsed_data.jsonl")

    # Create LangChain documents
    documents = []
    for item in data:
        # Add the prefix for nomic-embed-text
        page_content = "search_document: " + item.get("content", "")
        metadata = item.get("metadata", {})
        documents.append(Document(page_content=page_content, metadata=metadata))

    print(f"Created {len(documents)} documents with prefixes.")

    # Initialize LiteLLM embeddings
    embeddings = LiteLLMEmbeddings(
        litellm_api_base=LITELLM_BASE_URL,
        model_name=LITELLM_EMBEDDING_MODEL,
        api_key=LITELLM_API_KEY # Pass API key if required by your LiteLLM service
    )

    print("Initialized LiteLLM embeddings.")

    # Create and save the FAISS vector store
    print("Creating FAISS vector store...")
    vector_store = FAISS.from_documents(documents, embeddings)
    print("Vector store created.")

    vector_store.save_local("faiss_index")
    print("FAISS index saved to faiss_index/")

if __name__ == "__main__":
    main()
