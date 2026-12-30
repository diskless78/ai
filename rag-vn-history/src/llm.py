"""Build the prompt and call the chat model on the AI gateway."""
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from src import config

# Retry only failed connections: the request never reached the gateway, so it is safe
session = requests.Session()
session.mount("https://", HTTPAdapter(max_retries=Retry(total=None, connect=3, read=0, status=0, backoff_factor=1)))

SYSTEM_PROMPT = """You answer questions about Vietnamese history.
Use only the information in DOCUMENTS. Do not add facts from your own knowledge.
After each statement, cite the document number, for example [1].
If the documents do not contain the answer, say that you could not find it in the documents.
Answer in the same language as the question, briefly and clearly."""


def build_messages(question: str, hits: list[dict]) -> list[dict]:
    documents = "\n\n".join(f"[{number}] {hit['text']}" for number, hit in enumerate(hits, start=1))
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": f"DOCUMENTS:\n{documents}\n\nQUESTION: {question}"},
    ]


def generate(question: str, hits: list[dict]) -> str:
    response = session.post(
        config.AI_ENDPOINT,
        headers={"Authorization": f"Bearer {config.AI_API_KEY}"},
        json={"model": config.AI_MODEL, "messages": build_messages(question, hits), "temperature": 0.1},
        timeout=(10, 180),
    )
    if not response.ok:
        raise RuntimeError(f"AI gateway {response.status_code}: {response.text[:300]}")
    content = response.json()["choices"][0]["message"].get("content")
    if not content:
        raise RuntimeError("The model returned no answer text")
    return content.strip()
