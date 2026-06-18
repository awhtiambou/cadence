import chromadb
from core.llm import embed, chat

COLLECTION = "gtfs"
_col = chromadb.PersistentClient(path=".chroma").get_collection(COLLECTION)

SYSTEM_PROMPT = (
    "You are a precise assistant for the GTFS public-transit specification. "
    "Answer ONLY using the provided context. "
    "If the answer is not in the context, reply exactly: "
    "\"I don't know based on the GTFS spec provided.\" "
    "Cite the sources you used by their [breadcrumb] tags."
)

def retrieve(question: str, k: int = 4):
    qvec = embed([question])[0]  # same embedding model as the documents
    res = _col.query(query_embeddings=[qvec], n_results=k)
    return list(zip(res["documents"][0], res["metadatas"][0], res["distances"][0]))

def build_context(hits) -> str:
    # Tag each block with its source so the model can cite it
    return "\n\n---\n\n".join(
        f"Source: [{meta['breadcrumb']}]\n{doc}" for doc, meta, _ in hits
    )

def answer(question: str, k: int = 4):
    hits = retrieve(question, k)
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": f"Context:\n{build_context(hits)}\n\nQuestion: {question}"},
    ]
    reply = chat(messages, temperature=0.1)  # low temp for factual answers
    sources = [meta["breadcrumb"] for _, meta, _ in hits]
    return reply, sources