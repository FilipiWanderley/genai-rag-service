from fastapi import APIRouter
from schemas import UploadRequest, UploadResponse
from rag.pipeline import rag

router = APIRouter()


@router.post("/upload", response_model=UploadResponse)
async def upload(body: UploadRequest):
    """
    Receives raw text, splits it into chunks, generates embeddings,
    and stores everything in the in-memory vector store.

    FastAPI automatically validates `body` against UploadRequest —
    if `text` is empty or missing, it returns 422 before this runs.
    """
    chunks_added = rag.index(body.text)

    return UploadResponse(
        message="Text uploaded and indexed successfully",
        chunks_added=chunks_added,
        total_chunks=rag.total_chunks,
    )
