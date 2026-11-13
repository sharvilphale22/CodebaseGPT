import requests

from vector_store import search_code


OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL_NAME = "qwen3:1.7b"


def ask_codebase(question, repository=None):

    # Retrieve relevant code
    results = search_code(
        query=question,
        repository=repository,
        n_results=3
    )

    documents = results.get("documents", [[]])[0]
    metadatas = results.get("metadatas", [[]])[0]

    if not documents:
        return {
            "question": question,
            "answer": "No relevant code found.",
            "sources": []
        }

    context_parts = []
    sources = []

    for document, metadata in zip(documents, metadatas):

        context_parts.append(document)

        sources.append({
            "file_path": metadata["file_path"],
            "start_line": metadata["start_line"],
            "end_line": metadata["end_line"]
        })

    context = "\n\n".join(context_parts)

    prompt = f"""
You are CodebaseGPT, an AI assistant that explains software projects.

Answer using the provided code context.

Explain in simple English.
Do not invent functions or files.
If the context is insufficient, say so.

CODE CONTEXT:
{context}

USER QUESTION:
{question}
"""

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL_NAME,
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "stream": False
        },
        timeout=120
    )

    response.raise_for_status()

    answer = response.json()["message"]["content"]

    return {
        "question": question,
        "answer": answer,
        "sources": sources
    }