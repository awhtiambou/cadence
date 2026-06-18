import sys
from core.rag import answer

q = sys.argv[1] if len(sys.argv) > 1 else "How are trip frequencies defined?"
reply, sources = answer(q)
print("Q:", q)
print("\nA:", reply)
print("\nRetrieved sources:")
for s in sources:
    print("  -", s)