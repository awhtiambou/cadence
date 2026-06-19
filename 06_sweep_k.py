from statistics import mean
from core.rag import answer
from core.eval import EVAL_QUESTIONS, context_precision, context_sufficiency, answer_relevancy

print(f"{'k':>2} | precision | sufficiency | relevancy")
print("-" * 42)
for k in [1, 2, 3, 4, 6, 8]:
    P, S, R = [], [], []
    for q in EVAL_QUESTIONS:
        reply, _, contexts = answer(q, k=k, use_rerank=False)
        P.append(context_precision(q, contexts)[0])
        S.append(context_sufficiency(q, contexts)[0])
        R.append(answer_relevancy(q, reply)[0])
    print(f"{k:>2} | {mean(P):.3f}     | {mean(S):.3f}       | {mean(R):.3f}")