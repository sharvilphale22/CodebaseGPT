from code_chunker import chunk_code

print("STEP 1: Import successful", flush=True)

source_code = """
function testFunction() {
    console.log("Testing CodeBaseGPT");
}
""" * 1000

print("STEP 2: Source generated", flush=True)
print("Content length:", len(source_code), flush=True)

chunks = chunk_code(
    file_path="models/data.cjs",
    source_code=source_code,
    chunk_size=50,
    overlap=10
)

print("STEP 3: Chunking successful", flush=True)
print("Total chunks:", len(chunks), flush=True)