from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import os

# 1. Imported our new summarize function here
from app.llm.orchestrator import rag_chain, current_context, generate_repo_summary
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
            chunks = chunk_file(file_path, temp_path)
            all_chunks.extend(chunks)
            
        if not all_chunks:
            raise Exception("No processable target documents found.")
            
        from app.ingestion.repo_mapper import generate_repo_map
        repo_map_str = generate_repo_map(temp_path)
        current_context["repo_map"] = repo_map_str
        
        # --- 2. NEW: Extract README and Generate Summary ---
        print("\n⏳ Generating global repository summary via Mistral...")
        readme_content = ""
        readme_path = os.path.join(temp_path, "README.md")
        
        # Check for both uppercase and lowercase readme files
        if not os.path.exists(readme_path):
            readme_path = os.path.join(temp_path, "readme.md")
            
        if os.path.exists(readme_path):
            with open(readme_path, "r", encoding="utf-8", errors="ignore") as f:
                readme_content = f.read()
                
        # Call the LLM and save it to the global context
        current_context["repo_summary"] = generate_repo_summary(repo_map_str, readme_content)
        print("✅ Summary generated and pinned to context!")
        # ------------------------------------------------
        
        clear_vector_db()
        store_chunks(all_chunks)
        
        # Change the return statement at the bottom of @app.post("/ingest") to this:
        return {
            "status": "success", 
            "message": "Repository fully processed, chunked, and summarized!",
            "repo_summary": current_context["repo_summary"],
            "repo_map": current_context["repo_map"]
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/query")
def ask_question(request: QueryRequest):
    try:
        answer = rag_chain.invoke({"input": request.question})
        return {"question": request.question, "answer": answer}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))