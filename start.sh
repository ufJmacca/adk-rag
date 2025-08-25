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
