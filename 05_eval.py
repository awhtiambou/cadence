from statistics import mean
from core.rag import answer
from core.eval import faithfulness, answer_relevancy, context_precision

QUESTIONS = [
    "What is location_type in stops.txt and what are its possible values?",
    "What does frequencies.txt represent?",
    "What format are arrival_time and departure_time stored in?",
    "What is the primary key of stop_times.txt?",
    "What does route_type describe in routes.txt?",
    "Is agency.txt a required file?",
]

def run(use_rerank: bool):
    F, R, P = [], [], []
    for q in QUESTIONS:
        reply, _, contexts = answer(q, use_rerank=use_rerank)
        F.append(faithfulness(reply, contexts)[0])
        R.append(answer_relevancy(q, reply)[0])
        P.append(context_precision(q, contexts)[0])
    return mean(F), mean(R), mean(P)

print(f"{'Config':28} | faith | rel  | prec")
for label, ur in [("Bi-encoder only", False), ("+ Cross-encoder rerank", True)]:
    f, r, p = run(ur)
    print(f"{label:28} | {f:.3f} | {r:.3f} | {p:.3f}")