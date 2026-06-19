import json
import re
from core.llm import chat

JUDGE_SYSTEM = (
    "You are a strict evaluation judge. "
    'Respond ONLY with a JSON object: {"score": <float between 0 and 1>, "reason": "<short>"}.'
)

def _judge(prompt: str):
    raw = chat(
        [{"role": "system", "content": JUDGE_SYSTEM}, {"role": "user", "content": prompt}],
        temperature=0.0,
    )
    match = re.search(r"\{.*\}", raw, re.S)  # extract the JSON object
    data = json.loads(match.group(0))
    return float(data["score"]), data.get("reason", "")

def faithfulness(answer: str, contexts: list[str]):
    ctx = "\n\n".join(contexts)
    return _judge(
        f"Context:\n{ctx}\n\nAnswer:\n{answer}\n\n"
        "Is EVERY factual claim in the Answer directly supported by the Context? "
        "Score 1.0 if fully grounded, 0.0 if it contains unsupported/hallucinated claims."
    )

def answer_relevancy(question: str, answer: str):
    return _judge(
        f"Question:\n{question}\n\nAnswer:\n{answer}\n\n"
        "Does the Answer directly and completely address the Question? "
        "Score 1.0 if fully on-point, lower if off-topic or incomplete."
    )

def context_precision(question: str, contexts: list[str]):
    # Average per-chunk relevance: how clean is the retrieval?
    scores = []
    for c in contexts:
        s, _ = _judge(
            f"Question:\n{question}\n\nRetrieved passage:\n{c}\n\n"
            "Is this passage useful to answer the Question? Score 1.0 if relevant, 0.0 if not."
        )
        scores.append(s)
    return (sum(scores) / len(scores) if scores else 0.0), ""

EVAL_QUESTIONS = [
    "What is location_type in stops.txt and what are its possible values?",
    "What does frequencies.txt represent?",
    "What format are arrival_time and departure_time stored in?",
    "What is the primary key of stop_times.txt?",
    "What does route_type describe in routes.txt?",
    "Is agency.txt a required file?",
]

def context_sufficiency(question: str, contexts: list[str]):
    # Recall-style proxy: does the retrieved context hold ALL needed info? (no ground truth required)
    ctx = "\n\n".join(contexts)
    return _judge(
        f"Question:\n{question}\n\nContext:\n{ctx}\n\n"
        "Does the Context contain ALL information needed to fully and correctly "
        "answer the Question? Score 1.0 if fully sufficient, lower if key info is missing."
    )