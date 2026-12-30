"""Turn texts into vectors with bge-m3. The same code serves ingest and questions."""
from functools import lru_cache

from sentence_transformers import SentenceTransformer

from src.config import EMBEDDING_MODEL


@lru_cache(maxsize=1)
def get_model() -> SentenceTransformer:
    return SentenceTransformer(EMBEDDING_MODEL)


def embed(texts: list[str]) -> list[list[float]]:
    """Return one normalized 1024-number vector per text."""
    vectors = get_model().encode(texts, batch_size=8, normalize_embeddings=True,
                                 show_progress_bar=len(texts) > 8)
    return vectors.tolist()
