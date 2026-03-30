from pydantic import BaseModel, Field
from config import settings


class UploadRequest(BaseModel):
    text: str = Field(..., min_length=1, description="Raw text to index")


class UploadResponse(BaseModel):
    message: str
    chunks_added: int
    total_chunks: int


class AskRequest(BaseModel):
    question: str = Field(..., min_length=1, description="Question to answer")
    top_k: int = Field(
        default=settings.default_top_k,
        ge=1,
        le=20,
        description="Number of chunks to retrieve",
    )


class AskResponse(BaseModel):
    answer: str
    chunks_used: list[str]
