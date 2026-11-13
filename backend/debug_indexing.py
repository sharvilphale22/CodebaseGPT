print("STEP 1: Starting debug indexing")

from github_loader import extract_repository_files

print("STEP 2: Importing code chunker")

from code_chunker import chunk_code

print("STEP 3: Importing vector store")

from vector_store import store_chunks

print("STEP 4: Extracting repository")

github_url = "https://github.com/sharvilphale22/Sandip-bus-tracking"

repository_data = extract_repository_files(github_url)

print("Extracted files:", len(repository_data["files"]))

print("STEP 5: Generating code chunks", flush=True)

all_chunks = []

for index, file in enumerate(repository_data["files"], start=1):

    print(
        f"\nProcessing file {index}/"
        f"{len(repository_data['files'])}: "
        f"{file['file_path']}",
        flush=True
    )

    print(
        "Content length:",
        len(file["content"]),
        flush=True
    )

    chunks = chunk_code(
        file_path=file["file_path"],
        source_code=file["content"],
        chunk_size=50,
        overlap=10
    )

    print(
        "Chunks generated:",
        len(chunks),
        flush=True
    )

    all_chunks.extend(chunks)

print("\nTotal chunks:", len(all_chunks), flush=True)

print("STEP 6: Storing chunks")

store_chunks(
    chunks=all_chunks,
    repository=repository_data["repository"]
)

print("STEP 7: Indexing completed successfully!")