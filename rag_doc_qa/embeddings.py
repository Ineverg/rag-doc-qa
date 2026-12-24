from __future__ import annotations

import numpy as np
from fastembed import TextEmbedding

from rag_doc_qa.config import EMBED_CACHE, EMBED_MODEL

_MODEL: TextEmbedding | None = None


def get_model() -> TextEmbedding:
    global _MODEL
    if _MODEL is None:
        EMBED_CACHE.mkdir(parents=True, exist_ok=True)
        _MODEL = TextEmbedding(model_name=EMBED_MODEL, cache_dir=str(EMBED_CACHE))
    return _MODEL


def embed_passages(texts: list[str]) -> np.ndarray:
    if not texts:
        return np.zeros((0, 512), dtype=np.float32)
    vectors = [np.asarray(item, dtype=np.float32) for item in get_model().embed(texts)]
    matrix = np.vstack(vectors)
    return _normalize(matrix)


def embed_query(text: str) -> np.ndarray:
    model = get_model()
    if hasattr(model, "query_embed"):
        vector = np.asarray(next(model.query_embed(text)), dtype=np.float32)
    else:
        vector = np.asarray(next(model.embed([text])), dtype=np.float32)
    return _normalize(vector.reshape(1, -1))[0]


def _normalize(matrix: np.ndarray) -> np.ndarray:
    norms = np.linalg.norm(matrix, axis=1, keepdims=True)
    norms = np.clip(norms, 1e-12, None)
    return matrix / norms
