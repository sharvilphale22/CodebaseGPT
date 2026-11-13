def chunk_code(file_path, source_code, chunk_size=40, overlap=8):
    """
    Divide source code into smaller chunks.

    Each chunk stores:
    - Source code
    - File path
    - Starting line
    - Ending line
    """

    lines = source_code.splitlines()

    chunks = []

    if not lines:
        return chunks

    start = 0

    while start < len(lines):

        end = min(start + chunk_size, len(lines))

        chunk_text = "\n".join(lines[start:end])

        chunks.append({
            "content": chunk_text,
            "file_path": file_path,
            "start_line": start + 1,
            "end_line": end
        })

        if end == len(lines):
            break

        start = end - overlap

    return chunks