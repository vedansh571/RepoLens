import tempfile
from git import Repo
import os

def clone_github_repo(repo_url: str) -> str:
    """
    Clones a public GitHub repository into a temporary directory.
    Returns the absolute path to the cloned repository.
    """
    try:
        # Create a temporary directory that the OS will manage
        temp_dir = tempfile.mkdtemp(prefix="rag_repo_")
        
        print(f"Cloning {repo_url} into {temp_dir}...")
        
        # Programmatically run 'git clone'
        Repo.clone_from(repo_url, temp_dir)
        
        print("Clone successful!")
        return temp_dir
        
    except Exception as e:
        raise Exception(f"Failed to clone repository: {str(e)}")

# Quick test block to verify it works
if __name__ == "__main__":
    test_url = "https://github.com/octocat/Spoon-Knife"
    cloned_path = clone_github_repo(test_url)
    print(f"Repository contents: {os.listdir(cloned_path)}")