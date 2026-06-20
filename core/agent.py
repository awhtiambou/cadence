import json
from core.llm import _client, CHAT_MODEL
from core.rag import answer as rag_answer
from core.transit import find_stops, next_departures, routes_at_stop

TOOLS = [
    {"type": "function", "function": {
        "name": "search_spec",
        "description": "Answer questions about the GTFS specification (fields, files, formats, rules).",
        "parameters": {"type": "object",
            "properties": {"query": {"type": "string"}}, "required": ["query"]}}},
    {"type": "function", "function": {
        "name": "next_departures",
        "description": "Upcoming scheduled departures at an STM stop for today.",
        "parameters": {"type": "object", "properties": {
            "stop_name": {"type": "string"},
            "after": {"type": "string", "description": "HH:MM:SS, default 08:00:00"}},
            "required": ["stop_name"]}}},
    {"type": "function", "function": {
        "name": "routes_at_stop",
        "description": "List the routes/lines serving an STM stop.",
        "parameters": {"type": "object",
            "properties": {"stop_name": {"type": "string"}}, "required": ["stop_name"]}}},
    {"type": "function", "function": {
        "name": "find_stops",
        "description": "Find STM stops by partial name.",
        "parameters": {"type": "object",
            "properties": {"name": {"type": "string"}}, "required": ["name"]}}},
]

def _dispatch(name: str, args: dict):
    if name == "search_spec":
        reply, sources, _ = rag_answer(args["query"])
        return {"answer": reply, "sources": sources}
    if name == "next_departures":
        return next_departures(args["stop_name"], args.get("after", "08:00:00"))
    if name == "routes_at_stop":
        return routes_at_stop(args["stop_name"])
    if name == "find_stops":
        return find_stops(args["name"])
    return {"error": f"unknown tool {name}"}

SYSTEM = (
    "You are Cadence, a transit assistant for Montreal (STM) and the GTFS spec. "
    "Use search_spec for questions about the GTFS format/specification. "
    "Use the transit tools for real STM stops, routes, and departures. "
    "Base your answer only on tool results, be concise, and say which tool/source you used."
)

def run(question: str, max_steps: int = 5, verbose: bool = True, return_trace: bool = False):
    messages = [{"role": "system", "content": SYSTEM},
                {"role": "user", "content": question}]
    trace = []
    for _ in range(max_steps):
        resp = _client.chat.completions.create(
            model=CHAT_MODEL, messages=messages,
            tools=TOOLS, tool_choice="auto", temperature=0.1,
        )
        msg = resp.choices[0].message
        if not msg.tool_calls:
            return (msg.content, trace) if return_trace else msg.content
        messages.append({"role": "assistant", "content": msg.content,
                         "tool_calls": [tc.model_dump() for tc in msg.tool_calls]})
        for tc in msg.tool_calls:
            args = json.loads(tc.function.arguments)
            trace.append({"tool": tc.function.name, "args": args})
            if verbose:
                print(f"  [tool] {tc.function.name}({args})")
            result = _dispatch(tc.function.name, args)
            messages.append({"role": "tool", "tool_call_id": tc.id,
                             "content": json.dumps(result, ensure_ascii=False, default=str)})
    out = "Stopped: too many steps."
    return (out, trace) if return_trace else out