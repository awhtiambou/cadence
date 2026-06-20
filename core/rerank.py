from sentence_transformers import CrossEncoder

_model = None  # lazy: only load the (large) cross-encoder if reranking is actually used

def _get_model():
    global _model
    if _model is None:
        _model = CrossEncoder("BAAI/bge-reranker-base")
    return _model

def _clean(doc: str) -> str:
    # Strip the leading "[breadcrumb]\n" prefix; the cross-encoder wants clean passage text
    if doc.startswith("[") and "\n" in doc:
        return doc.split("\n", 1)[1]
    return doc

def rerank(question: str, hits, top_n: int = 4):
    model = _get_model()
    pairs = [(question, _clean(doc)) for doc, _, _ in hits]
    scores = model.predict(pairs)
    ranked = sorted(zip(hits, scores), key=lambda x: x[1], reverse=True)
    return [hit for hit, _ in ranked[:top_n]]