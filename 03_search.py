import sys
import chromadb
from core.llm import embed

q = sys.argv[1] if len(sys.argv) > 1 else "What does location_type mean in stops.txt?"
col = chromadb.PersistentClient(path=".chroma").get_collection("gtfs")

qvec = embed([q])[0]  # same embedding model as the documents
res = col.query(query_embeddings=[qvec], n_results=3)
for doc, meta, dist in zip(res["documents"][0], res["metadatas"][0], res["distances"][0]):
    print(f"\n[dist={dist:.3f}] {meta['breadcrumb']}")
    print(doc[:300])