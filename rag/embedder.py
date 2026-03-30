import requests
from config import settings

_EMBED_BASE = (
    f"https://generativelanguage.googleapis.com/v1beta/models"
    f"/{settings.embed_model}:embedContent?key={settings.gemini_api_key}"
)


def _embed_single(text: str) -> list[float]:
    payload = {"content": {"parts": [{"text": text}]}}
    response = requests.post(_EMBED_BASE, json=payload, timeout=30)
    response.raise_for_status()
    return response.json()["embedding"]["values"]


def embed(texts: list[str]) -> list[list[float]]:
    return [_embed_single(t) for t in texts]


def embed_one(text: str) -> list[float]:
    return embed([text])[0]
