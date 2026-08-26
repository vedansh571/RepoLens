import os
import shutil
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma

# Set up the embedding model
embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

# Where to save the database on your disk
DB_DIR = "../data/vector_db"

def clear_vector_db():
    """Wipes the existing Chroma database directory to start fresh."""
    if os.path.exists(DB_DIR):
        shutil.rmtree(DB_DIR)
        print("🧹 Cleared old vector database.")

def store_chunks(chunks):
    """Embeds documents and saves them to a fresh ChromaDB instance using batching and sanitization."""
    
    # --- NEW: Sanitize chunks to prevent ChromaDB crashes ---
    cleaned_chunks = []
    for chunk in chunks:
        # 1. Skip completely empty chunks
        if not chunk.page_content.strip():
            continue
            
        # 2. Clean metadata (Chroma only allows str, int, float, bool)
        clean_meta = {}
        for key, value in chunk.metadata.items():
            if value is None:
                continue  # Skip None values
            elif isinstance(value, (list, dict)):
                clean_meta[key] = str(value)  # Convert complex types to strings
            else:
                clean_meta[key] = value
                
        chunk.metadata = clean_meta
        cleaned_chunks.append(chunk)
    # ---------------------------------------------------------

    print(f"Embedding {len(cleaned_chunks)} sanitized chunks and saving to ChromaDB...")
    
    # Define a safe batch size to prevent SQLite variable limits
    BATCH_SIZE = 500
    vectorstore = None
    
    for i in range(0, len(cleaned_chunks), BATCH_SIZE):
        batch = cleaned_chunks[i : i + BATCH_SIZE]
        print(f"📦 Processing batch {i // BATCH_SIZE + 1} ({len(batch)} chunks)...")
        
        if vectorstore is None:
            # Initialize the database with the first batch
            vectorstore = Chroma.from_documents(
                documents=batch,
                embedding=embeddings,
                persist_directory=DB_DIR
            )
        else:
            # Add subsequent batches to the existing instance
            vectorstore.add_documents(documents=batch)
            
    print("✅ All batches successfully embedded!")
    return vectorstore

if __name__ == "__main__":
    from langchain_core.documents import Document
    
    # Create dummy chunks to test the database reset and storage
    test_chunks = [
        Document(page_content="def hello_world():\n    print('Hello GitHub!')", metadata={"file_path": "main.py"}),
        Document(page_content="class DatabaseConnector:\n    pass", metadata={"file_path": "db.py"})
    ]
    
    # 1. Wipe the old database
    clear_vector_db()
    
    # 2. Store the new chunks
    db = store_chunks(test_chunks)
    print("✅ Successfully stored embeddings in a fresh Chroma instance!")
    
    # 3. Test retrieval
    print("\n🔍 Testing a similarity search for 'hello':")
    results = db.similarity_search("hello", k=1)
    
    for res in results:
        print(f"Match found in: {res.metadata['file_path']}")
        print(f"Content: {res.page_content[:150]}...")