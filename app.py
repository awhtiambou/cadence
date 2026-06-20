from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from core.agent import run

app = FastAPI(title="Cadence")

class Query(BaseModel):
    question: str

@app.post("/ask")
def ask(q: Query):
    answer, trace = run(q.question, verbose=False, return_trace=True)
    return {"answer": answer, "tools_used": [t["tool"] for t in trace]}

@app.get("/", response_class=HTMLResponse)
def index():
    return PAGE

PAGE = """
<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Cadence — Talk to your transit data</title>
<style>
  :root { --bg:#0f1115; --card:#181b22; --ink:#e8eaed; --muted:#9aa0a6; --accent:#5b8cff; }
  * { box-sizing:border-box; } body { margin:0; background:var(--bg); color:var(--ink);
    font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif; }
  .wrap { max-width:760px; margin:0 auto; padding:48px 20px; }
  h1 { font-size:28px; margin:0 0 4px; } .sub { color:var(--muted); margin:0 0 28px; }
  .row { display:flex; gap:10px; } input { flex:1; padding:14px 16px; border-radius:10px;
    border:1px solid #2a2e37; background:var(--card); color:var(--ink); font-size:15px; }
  button { padding:14px 20px; border:0; border-radius:10px; background:var(--accent);
    color:#fff; font-weight:600; cursor:pointer; font-size:15px; }
  button:disabled { opacity:.5; cursor:default; }
  .chips { margin:14px 0 0; display:flex; flex-wrap:wrap; gap:8px; }
  .chip { font-size:13px; color:var(--muted); border:1px solid #2a2e37; border-radius:999px;
    padding:6px 12px; cursor:pointer; } .chip:hover { color:var(--ink); border-color:var(--accent); }
  .card { margin-top:26px; background:var(--card); border:1px solid #2a2e37; border-radius:12px;
    padding:20px; white-space:pre-wrap; line-height:1.55; display:none; }
  .tools { margin-top:14px; display:flex; gap:8px; flex-wrap:wrap; }
  .tool { font-size:12px; background:#222838; color:#9fc0ff; border-radius:6px; padding:4px 9px; }
  .muted { color:var(--muted); }
</style></head><body><div class="wrap">
  <h1>Cadence</h1>
  <p class="sub">Talk to your transit data — GTFS spec + live STM Montréal feed.</p>
  <div class="row">
    <input id="q" placeholder="Ask about the GTFS spec or the STM network…"
      onkeydown="if(event.key==='Enter')go()"/>
    <button id="btn" onclick="go()">Ask</button>
  </div>
  <div class="chips">
    <span class="chip" onclick="set(this)">Which lines serve Berri-UQAM?</span>
    <span class="chip" onclick="set(this)">Next departures from Berri-UQAM after 18:00?</span>
    <span class="chip" onclick="set(this)">What does location_type mean in stops.txt?</span>
  </div>
  <div id="out" class="card"></div>
<script>
function set(el){ document.getElementById('q').value = el.textContent; }
async function go(){
  const q = document.getElementById('q').value.trim(); if(!q) return;
  const btn = document.getElementById('btn'), out = document.getElementById('out');
  btn.disabled = true; out.style.display='block'; out.innerHTML = '<span class="muted">Thinking…</span>';
  try {
    const r = await fetch('/ask', {method:'POST', headers:{'Content-Type':'application/json'},
      body: JSON.stringify({question:q})});
    const d = await r.json();
    const tools = (d.tools_used||[]).map(t => '<span class="tool">'+t+'</span>').join('');
    out.innerHTML = d.answer.replace(/</g,'&lt;') +
      (tools ? '<div class="tools">'+tools+'</div>' : '');
  } catch(e){ out.textContent = 'Error: '+e; }
  finally { btn.disabled = false; }
}
</script></div></body></html>
"""