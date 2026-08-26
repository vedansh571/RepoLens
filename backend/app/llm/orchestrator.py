import os
from dotenv import load_dotenv
from langchain_mistralai import ChatMistralAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_chroma import Chroma
from app.embeddings.vector_store import embeddings, DB_DIR

load_dotenv()

def get_retriever():
    vectorstore = Chroma(persist_directory=DB_DIR, embedding_function=embeddings)
    return vectorstore.as_retriever(search_kwargs={"k": 4})

llm = ChatMistralAI(model="mistral-small-latest", temperature=0.3)

current_context = {
    "repo_map": "No repository ingested yet. Please ingest a public GitHub repository from the sidebar.",
    "repo_summary": "No summary available."
}

summary_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a senior developer analyzing a repository. Write a concise, high-level summary of what this project does based on its README and Architecture Map. Focus on its primary purpose and tech stack."),
    ("human", "### REPO MAP ###\n{repo_map}\n\n### README CONTENT ###\n{readme_content}")
])

summary_chain = summary_prompt | llm | StrOutputParser()

def generate_repo_summary(repo_map: str, readme_content: str) -> str:
    """Helper function to run the summary chain."""
    return summary_chain.invoke({
        "repo_map": repo_map, 
        "readme_content": readme_content if readme_content else "No README available."
    })

# --- UPDATED: Main Prompt with Architectural Routing Rules ---
system_prompt = (
    "You are an expert Technical Lead and developer assistant analyzing a GitHub repository.\n\n"
    "Here is the definitive summary of the project:\n"
    "### PROJECT SUMMARY ###\n"
    "{repo_summary}\n\n"
    "Here is the complete architectural map of the repository:\n"
    "### REPO MAP ###\n"
    "{repo_map}\n\n"
    "CORE CAPABILITY: If the user asks where to add a feature, modify code, or fix a bug, you must "
    "carefully inspect the REPO MAP above. Use your comprehensive understanding of standard software patterns "
    "to identify the exact relevant files and directories that need to be modified, even if their code contents "
    "are not present in the retrieved context chunks below.\n\n"
    "Use the following retrieved code chunks to guide detailed implementation questions. "
    "If you do not know the answer, state that you don't know. Always explicitly cite the file paths you referenced.\n\n"
    "### CONTEXT CHUNKS ###\n"
    "{context}"
)

prompt = ChatPromptTemplate.from_messages([
    ("system", system_prompt),
    ("human", "{input}"),
])

def format_docs(docs):
    return "\n\n".join(f"File: {doc.metadata.get('file_path', 'unknown')}\n{doc.page_content}" for doc in docs)

rag_chain = (
    {
        "context": lambda x: format_docs(get_retriever().invoke(x["input"])),
        "input": lambda x: x["input"],
        "repo_map": lambda x: current_context["repo_map"],
        "repo_summary": lambda x: current_context["repo_summary"]
    }
    | prompt
    | llm
    | StrOutputParser()
)