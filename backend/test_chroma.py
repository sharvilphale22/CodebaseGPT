import chromadb

print("Step 1: Initializing ChromaDB")

client = chromadb.PersistentClient(
    path="./test_chroma_db"
)

print("Step 2: Creating collection")

collection = client.get_or_create_collection(
    name="test_collection",
    metadata={"hnsw:space": "cosine"}
)

print("Step 3: Adding test documents")

collection.upsert(
    ids=["1", "2", "3"],
    documents=[
        "React is a JavaScript library.",
        "Node.js is a JavaScript runtime.",
        "Express is a Node.js framework."
    ],
    embeddings=[
        [0.1] * 384,
        [0.2] * 384,
        [0.3] * 384
    ],
    metadatas=[
        {"file": "react.js"},
        {"file": "node.js"},
        {"file": "express.js"}
    ]
)

print("Step 4: Checking stored documents")

print("Collection count:", collection.count())

print("Step 5: Testing vector search")

results = collection.query(
    query_embeddings=[[0.1] * 384],
    n_results=2
)

print("Search results:", results["documents"])

print("\nChromaDB test completed successfully!")