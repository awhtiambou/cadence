import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

_client = OpenAI(
    base_url=os.environ["AZURE_OPENAI_BASE_URL"],
    api_key=os.environ["AZURE_OPENAI_API_KEY"],
)
CHAT_MODEL = os.environ["AZURE_CHAT_DEPLOYMENT"]
EMBED_MODEL = os.environ["AZURE_EMBED_DEPLOYMENT"]

def embed(texts: list[str]) -> list[list[float]]:
    """Turn a list of texts into embedding vectors."""
    resp = _client.embeddings.create(model=EMBED_MODEL, input=texts)
    return [d.embedding for d in resp.data]

def chat(messages: list[dict], temperature: float = 0.2) -> str:
    resp = _client.chat.completions.create(
        model=CHAT_MODEL, messages=messages, temperature=temperature
    )
    return resp.choices[0].message.content