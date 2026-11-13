def chunk_code(file_path, source_code, chunk_size=50, overlap=10):

    if not isinstance(source_code, str):
        raise TypeError("source_code must be a string")

    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("Invalid overlap")

    lines = source_code.splitlines()

    if not lines:
        return []

    chunks = []
    total_lines = len(lines)

    start = 1

    while start <= total_lines:

        end = min(start + chunk_size - 1, total_lines)

        chunks.append({
            "file_path": file_path,
            "start_line": start,
            "end_line": end,
            "content": "\n".join(lines[start - 1:end])
        })

        if end >= total_lines:
            break

        start = end - overlap + 1

    return chunks
