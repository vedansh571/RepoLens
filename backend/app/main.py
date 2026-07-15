from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import os

from app.llm.orchestrator import rag_chain, current_context
from app.ingestion.github_fetcher import clone_github_repo
from app.ingestion.file_filter import filter_repo_files
from app.ingestion.code_chunker import chunk_file
from app.embeddings.vector_store import clear_vector_db, store_chunks

app = FastAPI(title="GitHub Repo Analyzer API", version="1.0.0")

class QueryRequest(BaseModel):
    question: str

class IngestRequest(BaseModel):
    repo_url: str

@app.get("/")
def read_root():
    return {"status": "success", "message": "API is live."}

@app.post("/ingest")
def ingest_repository(request: IngestRequest):
    try:
        temp_path = clone_github_repo(request.repo_url)
        valid_files = filter_repo_files(temp_path)
        
        all_chunks = []
        for file_path in valid_files:
            # Pass temp_path as the second argument here
            chunks = chunk_file(file_path, temp_path)
            all_chunks.extend(chunks)
            
        if not all_chunks:
            raise Exception("No processable target documents found.")
            
        from app.ingestion.repo_mapper import generate_repo_map
        current_context["repo_map"] = generate_repo_map(temp_path)
        
        clear_vector_db()
        store_chunks(all_chunks)
        
        return {"status": "success", "message": "Repository fully processed with grounded paths!"}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/query")
def ask_question(request: QueryRequest):
    try:
        answer = rag_chain.invoke({"input": request.question})
        return {"question": request.question, "answer": answer}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))