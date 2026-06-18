from pathlib import Path
from core.chunking import chunk_markdown

md = Path("data/raw/gtfs_reference.md").read_text(encoding="utf-8")
chunks = chunk_markdown(md, max_tokens=600, overlap=100)

toks = [c["tokens"] for c in chunks]
print(f"Total chunks : {len(chunks)}")
print(f"Tokens/chunk : min {min(toks)} | moyenne {sum(toks)//len(toks)} | max {max(toks)}")
print("\n--- Exemple (chunk #5) ---")
print(chunks[5]["content"][:800])