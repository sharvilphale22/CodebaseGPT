from repo_indexer import index_repository

github_url = "https://github.com/sharvilphale22/Sandip-bus-tracking"

result = index_repository(github_url)

print("\n========== INDEXING RESULT ==========")

print("Repository:", result["repository"])
print("Files:", result["total_files"])
print("Chunks:", result["total_chunks"])
print("Skipped Files:", result["skipped_files"])
print("Status:", result["status"])