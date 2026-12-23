from github_loader import extract_repository_files
from code_chunker import chunk_code
from vector_store import store_chunks


def index_repository(github_url):

    # Extract GitHub repository
    repository_data = extract_repository_files(github_url)

    repository_name = repository_data["repository"]

    all_chunks = []

    # Split files into code chunks
    for file in repository_data["files"]:

        chunks = chunk_code(
            file_path=file["file_path"],
            source_code=file["content"],
            chunk_size=50,
            overlap=10
        )

        all_chunks.extend(chunks)

    if not all_chunks:
        raise ValueError(
            "No supported code files found in repository."
        )

    # Generate embeddings and store in ChromaDB
    store_chunks(
        chunks=all_chunks,
        repository=repository_name
    )

    return {
        "repository": repository_name,
        "total_files": repository_data["total_extracted"],
        "total_chunks": len(all_chunks),
        "skipped_files": repository_data["skipped_files"],
        "status": "success"
    }