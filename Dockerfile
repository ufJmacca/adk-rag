# Use a lightweight Python base image
FROM python:latest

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
RUN chmod +x start.sh

# Define the command to run the application
CMD ["./start.sh"]
