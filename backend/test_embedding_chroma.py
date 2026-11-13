print("Step 1: Importing embedding model")

from embedding_model import generate_embeddings

print("Step 2: Importing ChromaDB")

import chromadb

print("Step 3: Initializing ChromaDB")

client = chromadb.PersistentClient(
    path="./test_embedding_chroma_db"
)

collection = client.get_or_create_collection(
    name="embedding_test",
    metadata={"hnsw:space": "cosine"}
)

print("Step 4: Generating embeddings")

documents = [
    "React is a JavaScript library.",
    "Node.js is a JavaScript runtime.",
    "Express is a backend framework."
]

embeddings = generate_embeddings(documents)

print("Embedding shape:", embeddings.shape)

print("Step 5: Storing embeddings")

collection.upsert(
    ids=["1", "2", "3"],
    documents=documents,
    embeddings=embeddings.tolist()
)

print("Stored documents:", collection.count())

print("Step 6: Testing search")

query_embedding = generate_embeddings(
    ["What is React?"]
)

results = collection.query(
    query_embeddings=query_embedding.tolist(),
    n_results=2
)

print("Search results:", results["documents"])

print("\nSUCCESS: Embedding + ChromaDB working!")