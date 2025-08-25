import streamlit as st
import json
import os
import uuid
from datetime import datetime
from dotenv import load_dotenv

from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import LiteLLMEmbeddings
from langchain_community.llms import LiteLLM
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser

# Load environment variables from .env file
load_dotenv()

# --- Configuration --- 
LITELLM_BASE_URL = os.getenv("LITELLM_BASE_URL")
LITELLM_LLM_MODEL = os.getenv("LITELLM_LLM_MODEL")
LITELLM_EMBEDDING_MODEL = os.getenv("LITELLM_EMBEDDING_MODEL")
LITELLM_API_KEY = os.getenv("LITELLM_API_KEY") # Get API key

FAISS_INDEX_PATH = "faiss_index"
CONVERSATIONS_DIR = "conversations"

# Ensure conversations directory exists
os.makedirs(CONVERSATIONS_DIR, exist_ok=True)

# --- Helper Functions for Session Management ---
def get_conversation_files():
    return sorted([f for f in os.listdir(CONVERSATIONS_DIR) if f.endswith(".json")], reverse=True)

def save_conversation(session_id, history):
    file_path = os.path.join(CONVERSATIONS_DIR, f"{session_id}.json")
    with open(file_path, "w") as f:
        json.dump(history, f)

def load_conversation(session_id):
    file_path = os.path.join(CONVERSATIONS_DIR, f"{session_id}.json")
    if os.path.exists(file_path):
        with open(file_path, "r") as f:
            return json.load(f)
    return []

# --- RAG Chain Setup (cached to avoid re-loading on every rerun) ---
@st.cache_resource
def setup_rag_chain():
    print("Setting up RAG chain...")
    embeddings = LiteLLMEmbeddings(
        litellm_api_base=LITELLM_BASE_URL,
        model_name=LITELLM_EMBEDDING_MODEL,
        api_key=LITELLM_API_KEY
    )
    vector_store = FAISS.load_local(FAISS_INDEX_PATH, embeddings, allow_dangerous_deserialization=True)
    retriever = vector_store.as_retriever()

    llm = LiteLLM(
        litellm_api_base=LITELLM_BASE_URL,
        model_name=LITELLM_LLM_MODEL,
        api_key=LITELLM_API_KEY
    )

    template = """
    You are a helpful assistant for the adk-python library. Use the following pieces of context to answer the question at the end. 
    If you don't know the answer, just say that you don't know, don't try to make up an answer.
    Provide code examples when relevant.

    Context: {context}

    Question: {question}

    Helpful Answer:
    """
    prompt = ChatPromptTemplate.from_template(template)

    rag_chain = (
        {"context": (lambda x: "search_query: " + x["question"]) | retriever, "question": RunnablePassthrough()}
        | prompt
        | llm
        | StrOutputParser()
    )
    print("RAG chain setup complete.")
    return rag_chain

# --- Streamlit UI --- 
st.title("adk-python RAG Chatbot")

# Sidebar for conversation management
with st.sidebar:
    st.header("Conversations")
    
    if st.button("New Chat", use_container_width=True):
        st.session_state.session_id = str(uuid.uuid4())
        st.session_state.messages = []
        st.success(f"Started new chat: {st.session_state.session_id[:8]}...")
        st.rerun()

    conversation_files = get_conversation_files()
    selected_conversation = st.selectbox(
        "Load Chat",
        ["--- Select a chat ---"] + conversation_files,
        key="load_chat_select",
        index=0
    )

    if selected_conversation != "--- Select a chat ---":
        session_id_to_load = selected_conversation.replace(".json", "")
        if st.session_state.get("session_id") != session_id_to_load:
            st.session_state.session_id = session_id_to_load
            st.session_state.messages = load_conversation(session_id_to_load)
            st.success(f"Loaded chat: {st.session_state.session_id[:8]}...")
            st.rerun()

    # Display current session ID
    if "session_id" not in st.session_state:
        st.session_state.session_id = str(uuid.uuid4())
        st.session_state.messages = [] # Initialize messages for new session
    st.info(f"Current Chat ID: {st.session_state.session_id[:8]}...")

# Display chat messages from history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Accept user input
if prompt := st.chat_input("Ask a question about adk-python..."):
    # Add user message to chat history
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Get LLM response
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        full_response = ""
        rag_chain = setup_rag_chain()
        for chunk in rag_chain.stream({"question": prompt}):
            full_response += chunk
            message_placeholder.markdown(full_response + "|")
        message_placeholder.markdown(full_response)
    st.session_state.messages.append({"role": "assistant", "content": full_response})
    
    # Save conversation after each turn
    save_conversation(st.session_state.session_id, st.session_state.messages)