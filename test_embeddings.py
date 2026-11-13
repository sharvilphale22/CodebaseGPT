from embedding_model import generate_embeddings

sample_texts = [
    "This function handles user login.",
    "This function fetches all students.",
    "This function connects to the database."
]

embeddings = generate_embeddings(sample_texts)

print("Total embeddings:", len(embeddings))
print("Vector dimensions:", embeddings.shape)
print("\nFirst embedding:")
print(embeddings[0][:10])