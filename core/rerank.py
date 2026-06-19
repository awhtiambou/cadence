from sentence_transformers import CrossEncoder

# Cross-encoder scores (query, passage) jointly -> more accurate than cosine, but slower.
# We only use it to re-rank a small candidate set from the bi-encoder retrieval.
_model = CrossEncoder("BAAI/bge-reranker-base")

def _clean(doc: str) -> str:
    # Strip the leading "[breadcrumb]\n" prefix; the cross-encoder wants clean passage text
    if doc.startswith("[") and "\n" in doc:
        return doc.split("\n", 1)[1]
    return doc

def rerank(question: str, hits, top_n: int = 4):
    pairs = [(question, _clean(doc)) for doc, _, _ in hits]
    scores = _model.predict(pairs)
    ranked = sorted(zip(hits, scores), key=lambda x: x[1], reverse=True)
    return [hit for hit, _ in ranked[:top_n]]