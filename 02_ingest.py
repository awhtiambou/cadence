from pathlib import Path
import chromadb
from core.chunking import chunk_markdown
from core.llm import embed

DB_PATH, COLLECTION = ".chroma", "gtfs"

def batched(items, n):
    for i in range(0, len(items), n):
        yield items[i:i + n]

def main():
    md = Path("data/raw/gtfs_reference.md").read_text(encoding="utf-8")
    chunks = chunk_markdown(md, max_tokens=600, overlap=100)
    print(f"{len(chunks)} chunks to embed...")

    client = chromadb.PersistentClient(path=DB_PATH)
    # Reset the collection for a clean, reproducible ingest
    if COLLECTION in [c.name for c in client.list_collections()]:
        client.delete_collection(COLLECTION)
    col = client.create_collection(COLLECTION, metadata={"hnsw:space": "cosine"})

    ids = [f"chunk-{i}" for i in range(len(chunks))]
    docs = [c["content"] for c in chunks]
    metas = [{"breadcrumb": c["breadcrumb"], "tokens": c["tokens"]} for c in chunks]

    # Embed in batches to stay within per-request limits
    vectors = []
    for batch in batched(docs, 20):
        vectors.extend(embed(batch))

    col.add(ids=ids, documents=docs, metadatas=metas, embeddings=vectors)
    print(f"Stored {col.count()} chunks in '{COLLECTION}' (cosine).")

if __name__ == "__main__":
    main()