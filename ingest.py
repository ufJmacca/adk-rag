
import json
from langchain_community.embeddings import OllamaEmbeddings
from langchain_community.vectorstores import FAISS
from langchain.docstore.document import Document

def main():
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

    # Initialize Ollama embeddings
    embeddings = OllamaEmbeddings(
        base_url="http://192.168.0.32:11434",
        model="nomic-embed-text"
    )

    print("Initialized Ollama embeddings.")

    # Create and save the FAISS vector store
    print("Creating FAISS vector store...")
    vector_store = FAISS.from_documents(documents, embeddings)
    print("Vector store created.")

    vector_store.save_local("faiss_index")
    print("FAISS index saved to faiss_index/")

if __name__ == "__main__":
    main()
