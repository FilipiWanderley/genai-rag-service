import requests
from fastapi import APIRouter, HTTPException
from schemas import AskRequest, AskResponse
from rag.pipeline import rag
from config import settings

router = APIRouter()

_GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"


@router.post("/ask", response_model=AskResponse)
async def ask(body: AskRequest):
    relevant_chunks = rag.retrieve(body.question, k=body.top_k)

    if relevant_chunks:
        context = "\n\n---\n\n".join(relevant_chunks)
    else:
        context = "No documents have been uploaded yet."

    system_prompt = (
        "You are a helpful assistant. Answer the user's question using only "
        "the context provided below. If the context does not contain enough "
        "information, say so clearly.\n\n"
        f"Context:\n{context}"
    )

    payload = {
        "model": settings.chat_model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": body.question},
        ],
    }
    headers = {"Authorization": f"Bearer {settings.groq_api_key}"}

    response = requests.post(_GROQ_URL, json=payload, headers=headers, timeout=30)
    if not response.ok:
        raise HTTPException(status_code=response.status_code, detail=response.text)

    answer = response.json()["choices"][0]["message"]["content"]
    return AskResponse(answer=answer, chunks_used=relevant_chunks)
