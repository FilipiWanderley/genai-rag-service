from rag.chunker import split
from rag.embedder import embed, embed_one
from rag.retriever import VectorStore


class RAGPipeline:
    """
    Orchestrates the three RAG steps:
      1. Chunk  — split raw text into manageable pieces
      2. Embed  — turn each piece (and later each query) into a vector
      3. Retrieve — find the pieces most similar to the query

    Keeping these steps in one class means routers only depend on this
    interface; swapping the chunker or vector store requires changes
    in one place only.
    """

    def __init__(self) -> None:
        self._store = VectorStore()

    # ── indexing ──────────────────────────────────────────────────────────

    def index(self, text: str) -> int:
        """
        Index *text* into the vector store.
        Returns the number of chunks created.
        """
        chunks = split(text)          # 1. chunk
        embeddings = embed(chunks)    # 2. embed (single batched API call)
        self._store.add_batch(chunks, embeddings)  # 3. store
        return len(chunks)

    # ── retrieval ─────────────────────────────────────────────────────────

    def retrieve(self, question: str, k: int) -> list[str]:
        """
        Embed *question* and return the *k* most relevant stored chunks.
        Returns an empty list when nothing has been indexed yet.
        """
        query_embedding = embed_one(question)   # embed the query
        return self._store.search(query_embedding, k=k)

    # ── info ──────────────────────────────────────────────────────────────

    @property
    def total_chunks(self) -> int:
        return self._store.total_chunks


# Application-wide singleton — shared across all requests.
rag = RAGPipeline()
