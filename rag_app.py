from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import OllamaEmbeddings
from langchain_community.llms import Ollama
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser

def main():
    print("Loading FAISS index...")
    embeddings = OllamaEmbeddings(
        base_url="http://192.168.0.32:11434",
        model="nomic-embed-text"
    )
    vector_store = FAISS.load_local("faiss_index", embeddings, allow_dangerous_deserialization=True)
    retriever = vector_store.as_retriever()

    print("Initializing Ollama LLM...")
    llm = Ollama(
        base_url="http://192.168.0.32:11434",
        model="gpt-oss:20b"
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
        {"context": (lambda x: "search_query: " + x["question"]) | retriever, "question": lambda x: x["question"]}
        | prompt
        | llm
        | StrOutputParser()
    )

    print("RAG application ready. Ask a question or type 'exit' to quit.")

    while True:
        try:
            question = input("\nQuestion: ")
            if question.lower() == 'exit':
                break
            
            print("\nAnswer:")
            for chunk in rag_chain.stream({"question": question}):
                print(chunk, end="", flush=True)
            print("\n")

        except KeyboardInterrupt:
            break

if __name__ == "__main__":
    main()
