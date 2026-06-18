import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(
    base_url=os.environ["AZURE_OPENAI_BASE_URL"],
    api_key=os.environ["AZURE_OPENAI_API_KEY"],
)

print("=== Modèles/déploiements visibles sur le endpoint ===")
try:
    for m in client.models.list():
        print("  -", m.id)
except Exception as e:
    print("  models.list a échoué:", str(e)[:120])

print("\n=== Test CHAT ===")
try:
    r = client.chat.completions.create(
        model=os.environ["AZURE_CHAT_DEPLOYMENT"],
        messages=[{"role": "user", "content": "ping"}],
    )
    print("  [OK] chat ->", r.choices[0].message.content[:50])
except Exception as e:
    print("  [✗] chat ->", str(e)[:140])

print("\n=== Test EMBEDDINGS ===")
try:
    emb = client.embeddings.create(
        model=os.environ["AZURE_EMBED_DEPLOYMENT"], input="ping"
    )
    print("  [OK] embeddings -> dim", len(emb.data[0].embedding))
except Exception as ex:
    print("  [✗] embeddings ->", str(ex)[:140])