from config import settings


def split(text: str, size: int = None, overlap: int = None) -> list[str]:
    """
    Splits *text* into overlapping fixed-size character chunks.

    Why overlap?
    A sentence that sits on a chunk boundary would be cut in half.
    The overlap window re-includes the tail of the previous chunk so
    that boundary sentences stay intact in at least one chunk.

    Example with size=10, overlap=3, text="abcdefghijklmnop":
        chunk 0 → "abcdefghij"   (start=0,  end=10)
        chunk 1 → "hijklmnop"    (start=7,  end=17)  ← "hij" repeated
    """
    size = size or settings.chunk_size
    overlap = overlap or settings.chunk_overlap

    chunks: list[str] = []
    start = 0

    while start < len(text):
        end = start + size          # exclusive end of this chunk
        chunks.append(text[start:end])
        start += size - overlap     # step back by `overlap` chars before next chunk

    return chunks
