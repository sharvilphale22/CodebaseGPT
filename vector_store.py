import chromadb
import hashlib

from embedding_model import generate_embeddings


# Persistent ChromaDB storage
client = chromadb.PersistentClient(
    path="./chroma_db"
)


# Create or access collection
collection = client.get_or_create_collection(
    name="codebase_embeddings",
    metadata={"hnsw:space": "cosine"}
)


def store_chunks(chunks, repository="local-test"):

    if not chunks:
        print("No chunks available to store.")
        return

    # Remove old data of the same repository
    collection.delete(
        where={"repository": repository}
    )

    documents = [
        chunk["content"] for chunk in chunks
    ]

    # Generate embeddings
    embeddings = generate_embeddings(documents)

    ids = []
    metadatas = []

    for chunk in chunks:

        unique_text = (
            f'{repository}_'
            f'{chunk["file_path"]}_'
            f'{chunk["start_line"]}_'
            f'{chunk["end_line"]}'
        )

        unique_id = hashlib.sha256(
            unique_text.encode()
        ).hexdigest()

        ids.append(unique_id)

        metadatas.append({
            "repository": repository,
            "file_path": chunk["file_path"],
            "start_line": chunk["start_line"],
            "end_line": chunk["end_line"]
        })

    # Store in ChromaDB
    collection.upsert(
        ids=ids,
        documents=documents,
        embeddings=embeddings.tolist(),
        metadatas=metadatas
    )

    print(
        f"Successfully stored {len(chunks)} chunks "
        f"from {repository}"
    )


def search_code(query, repository=None, n_results=3):

    if repository:

        matching = collection.get(
            where={"repository": repository},
            include=[]
        )

        available = len(matching["ids"])

    else:

        available = collection.count()

    if available == 0:
        return {
            "documents": [[]],
            "metadatas": [[]],
            "distances": [[]]
        }

    query_embedding = generate_embeddings([query])

    results = collection.query(
        query_embeddings=query_embedding.tolist(),
        n_results=min(n_results, available),
        where={"repository": repository} if repository else None
    )

    return results