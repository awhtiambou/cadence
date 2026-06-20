import sys
from core.agent import run

q = sys.argv[1] if len(sys.argv) > 1 else "Which lines serve Berri-UQAM?"
print("Q:", q, "\n")
print("A:", run(q))