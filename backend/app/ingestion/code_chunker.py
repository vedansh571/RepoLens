import os
import ast
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter, Language

EXTENSION_MAPPING = {
    '.js': Language.JS,
    '.html': Language.HTML,
    '.md': Language.MARKDOWN,
}

def extract_python_blocks(file_path: str, content: str, repo_path: str = None) -> list[Document]:
    """Uses Python's AST to extract full functions and classes with normalized paths."""
    documents = []
    # Calculate a clean relative path if repo_path is provided
    display_path = os.path.relpath(file_path, repo_path) if repo_path else file_path
    
    try:
        tree = ast.parse(content)
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                chunk_text = ast.get_source_segment(content, node)
                if chunk_text:
                    # Ground the path inside the text content so vector search can find it by filename/folder
                    grounded_content = f"# File: {display_path}\n{chunk_text}"
                    
                    metadata = {
                        "file_path": display_path,
                        "language": "python",
                        "block_type": type(node).__name__,
                        "block_name": node.name
                    }
                    documents.append(Document(page_content=grounded_content, metadata=metadata))
    except SyntaxError:
        pass
        
    return documents

def chunk_file(file_path: str, repo_path: str = None) -> list[Document]:
    """Routes the file to the smart chunker and grounds file paths into text blocks."""
    _, ext = os.path.splitext(file_path)
    display_path = os.path.relpath(file_path, repo_path) if repo_path else file_path
    
    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()
        
    if ext.lower() == '.py':
        return extract_python_blocks(file_path, content, repo_path)
        
    language = EXTENSION_MAPPING.get(ext.lower())
    if language:
        splitter = RecursiveCharacterTextSplitter.from_language(
            language=language, chunk_size=1000, chunk_overlap=200
        )
    else:
        splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
        
    chunks = splitter.create_documents(
        texts=[content], 
        metadatas=[{"file_path": display_path, "language": str(language) if language else "unknown"}]
    )
    
    # Prepend the file path to fallback text chunks as well
    for chunk in chunks:
        chunk.page_content = f"File: {display_path}\n{chunk.page_content}"
        
    return chunks