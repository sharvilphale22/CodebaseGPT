from code_chunker import chunk_code

sample_code = """
function loginUser(email, password) {
    return authenticate(email, password);
}

function fetchUsers() {
    return getUsers();
}
"""

chunks = chunk_code(
    file_path="sample.js",
    source_code=sample_code,
    chunk_size=4,
    overlap=1
)

print("Total chunks:", len(chunks))

for index, chunk in enumerate(chunks, start=1):
    print(f"\n--- Chunk {index} ---")
    print("File:", chunk["file_path"])
    print("Lines:", chunk["start_line"], "-", chunk["end_line"])
    print("Code:")
    print(chunk["content"])