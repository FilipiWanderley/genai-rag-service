import math
from dataclasses import dataclass, field


@dataclass
class Chunk:
    text: str
    embedding: list[float]


class VectorStore:
    """
    In-memory vector store.

    Stores (text, embedding) pairs and retrieves the *k* most similar
    chunks to a query embedding using cosine similarity.

    Cosine similarity measures the angle between two vectors:
      - 1.0  → identical direction (very relevant)
      - 0.0  → perpendicular      (unrelated)
      - -1.0 → opposite direction (contrasting)

    It ignores magnitude, so a long document and a short one can score
    equally as long as they talk about the same topic.
    """

    def __init__(self) -> None:
        self._chunks: list[Chunk] = []

    # ── write ─────────────────────────────────────────────────────────────

    def add(self, text: str, embedding: list[float]) -> None:
        self._chunks.append(Chunk(text=text, embedding=embedding))

    def add_batch(self, texts: list[str], embeddings: list[list[float]]) -> None:
        for text, emb in zip(texts, embeddings):
            self.add(text, emb)

    # ── read ──────────────────────────────────────────────────────────────

    def search(self, query_embedding: list[float], k: int) -> list[str]:
        """Return the texts of the *k* chunks closest to *query_embedding*."""
        if not self._chunks:
            return []

        scored = [
            (self._cosine(query_embedding, chunk.embedding), chunk.text)
            for chunk in self._chunks
        ]
        # Sort descending so the most similar chunks come first.
        scored.sort(key=lambda pair: pair[0], reverse=True)

        return [text for _, text in scored[:k]]

    @property
    def total_chunks(self) -> int:
        return len(self._chunks)

    # ── internal ──────────────────────────────────────────────────────────

    @staticmethod
    def _cosine(a: list[float], b: list[float]) -> float:
        """
        cosine(a, b) = (a · b) / (|a| × |b|)

        dot product  →  how much the vectors point in the same direction
        norms        →  normalise so that vector length doesn't skew the score
        """
        dot = sum(x * y for x, y in zip(a, b))
        norm_a = math.sqrt(sum(x * x for x in a))
        norm_b = math.sqrt(sum(x * x for x in b))
        if norm_a == 0 or norm_b == 0:
            return 0.0
        return dot / (norm_a * norm_b)
