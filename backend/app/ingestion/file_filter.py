import os

# Constants from your project brief
MAX_FILES = 300
MAX_SIZE_MB = 20

# What to ignore
EXCLUDE_DIRS = {'.git', 'node_modules', 'venv', 'env', 'dist', 'build', '__pycache__'}
EXCLUDE_EXTENSIONS = {'.png', '.jpg', '.jpeg', '.gif', '.ico', '.pdf', '.zip', '.tar', '.gz', '.mp4'}
EXCLUDE_FILES = {'package-lock.json', 'yarn.lock', 'pnpm-lock.yaml'}

def filter_repo_files(repo_path):
    valid_files = []
    total_size = 0
    
    # os.walk goes through every folder and subfolder
    for root, dirs, files in os.walk(repo_path):
        # Modify dirs in-place to skip excluded directories entirely
        dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS]
        
        for file in files:
            # Skip excluded specific files (like lockfiles)
            if file in EXCLUDE_FILES:
                continue
            
            # Skip excluded extensions (like images)
            _, ext = os.path.splitext(file)
            if ext.lower() in EXCLUDE_EXTENSIONS:
                continue
            
            file_path = os.path.join(root, file)
            
            # Get file size in MB
            try:
                size_mb = os.path.getsize(file_path) / (1024 * 1024)
            except OSError:
                continue # Skip if file can't be read
            
            total_size += size_mb
            valid_files.append(file_path)
            
            # Enforce limits
            if len(valid_files) >= MAX_FILES or total_size >= MAX_SIZE_MB:
                print(f"⚠️ Reached limits: {len(valid_files)} files, {total_size:.2f} MB")
                return valid_files
                
    return valid_files

if __name__ == "__main__":
    # Test it on the repo we just downloaded
    test_path = "../data/repos/Spoon-Knife" 
    
    print("Filtering files...")
    filtered = filter_repo_files(test_path)
    
    print(f"\n✅ Found {len(filtered)} valid files. Here they are:")
    for f in filtered:
        # Print the path relative to the repo to keep it clean for viewing
        print(f" - {os.path.relpath(f, test_path)}")