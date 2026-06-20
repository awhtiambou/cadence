import chromadb
from core.llm import embed, chat
from core.rerank import rerank
from pathlib import Path

_DB_PATH = str(Path(__file__).resolve().parent.parent / ".chroma")

COLLECTION = "gtfs"
_col = chromadb.PersistentClient(path=_DB_PATH).get_collection(COLLECTION)

SYSTEM_PROMPT = (
    "You are a precise assistant for the GTFS public-transit specification. "
    "Answer ONLY using the provided context. "
    "If the answer is not in the context, reply exactly: "
    "\"I don't know based on the GTFS spec provided.\" "
    "Cite the sources you used by their [breadcrumb] tags."
)

def retrieve(question: str, k: int = 3, candidates: int = 10, use_rerank: bool = False):
    qvec = embed([question])[0]  # same embedding model as the documents
    n = candidates if use_rerank else k
    res = _col.query(query_embeddings=[qvec], n_results=n)
    hits = list(zip(res["documents"][0], res["metadatas"][0], res["distances"][0]))
    if use_rerank:
        hits = rerank(question, hits, top_n=k)  # cross-encoder picks the best k
    return hits

def build_context(hits) -> str:
    # Tag each block with its source so the model can cite it
    return "\n\n---\n\n".join(
        f"Source: [{meta['breadcrumb']}]\n{doc}" for doc, meta, _ in hits
    )

def answer(question: str, k: int = 3, use_rerank: bool = False):
    hits = retrieve(question, k, use_rerank=use_rerank)
    contexts = [doc for doc, _, _ in hits]
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": f"Context:\n{build_context(hits)}\n\nQuestion: {question}"},
    ]
    reply = chat(messages, temperature=0.1)
    sources = [meta["breadcrumb"] for _, meta, _ in hits]
    return reply, sources, contexts