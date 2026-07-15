import os
from dotenv import load_dotenv
from langchain_mistralai import ChatMistralAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_chroma import Chroma
from app.embeddings.vector_store import embeddings, DB_DIR

load_dotenv()

# We use a helper function to instantiate the retriever dynamically on demand
def get_retriever():
    vectorstore = Chroma(persist_directory=DB_DIR, embedding_function=embeddings)
    return vectorstore.as_retriever(search_kwargs={"k": 4})

llm = ChatMistralAI(model="mistral-small-latest", temperature=0.3)

# A simple mutable container to hold our dynamic architecture map at runtime
current_context = {
    "repo_map": "No repository ingested yet. Please ingest a public GitHub repository from the sidebar."
}

system_prompt = (
    "You are a helpful developer assistant analyzing a GitHub repository. "
    "Here is the architectural map of the entire repository to help you understand the structure:\n"
    "### REPO MAP ###\n"
    "{repo_map}\n\n"
    "Use the following retrieved code chunks to answer the user's question. "
    "If you don't know the answer, just say that you don't know. "
    "Always cite the file paths you used.\n\n"
    "### CONTEXT ###\n"
    "{context}"
)

prompt = ChatPromptTemplate.from_messages([
    ("system", system_prompt),
    ("human", "{input}"),
])

def format_docs(docs):
    return "\n\n".join(f"File: {doc.metadata.get('file_path', 'unknown')}\n{doc.page_content}" for doc in docs)

# The updated LCEL pipeline reads straight from get_retriever() and current_context
rag_chain = (
    {
        "context": lambda x: format_docs(get_retriever().invoke(x["input"])),
        "input": lambda x: x["input"],
        "repo_map": lambda x: current_context["repo_map"]
    }
    | prompt
    | llm
    | StrOutputParser()
)