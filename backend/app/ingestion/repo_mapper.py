import os
from app.ingestion.file_filter import filter_repo_files

def generate_repo_map(repo_path):
    # Use our existing filter to get only the valid files
    valid_files = filter_repo_files(repo_path)
    
    if not valid_files:
        return "No valid files found."
        
    tree_str = "Repository Architecture Map:\n"
    
    # Sort them alphabetically for a clean tree view
    for file_path in sorted(valid_files):
        # Strip out the absolute system path to keep it clean
        rel_path = os.path.relpath(file_path, repo_path)
        tree_str += f" - {rel_path}\n"
        
    return tree_str

if __name__ == "__main__":
    # Test it on our Spoon-Knife repo
    test_path = "../data/repos/Spoon-Knife"
    
    if os.path.exists(test_path):
        print("Generating Repo Map...\n")
        repo_map_output = generate_repo_map(test_path)
        print(repo_map_output)
    else:
        print("⚠️ Test repository not found.")