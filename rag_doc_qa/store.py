from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from rag_doc_qa.chunking import Chunk
from rag_doc_qa.config import INDEX_DIR


CHUNKS_FILE = INDEX_DIR / "chunks.json"
VECTORS_FILE = INDEX_DIR / "vectors.npy"
META_FILE = INDEX_DIR / "meta.json"


def save_index(chunks: list[Chunk], vectors: np.ndarray, sources: list[str]) -> None:
    INDEX_DIR.mkdir(parents=True, exist_ok=True)
    CHUNKS_FILE.write_text(
        json.dumps([chunk.to_dict() for chunk in chunks], ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    np.save(VECTORS_FILE, vectors)
    META_FILE.write_text(
        json.dumps(
            {
                "chunk_count": len(chunks),
                "sources": sources,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )


def load_index() -> tuple[list[Chunk], np.ndarray, dict]:
    if not CHUNKS_FILE.exists() or not VECTORS_FILE.exists():
        raise FileNotFoundError("还没有可用索引，请先导入文档。")
    raw_chunks = json.loads(CHUNKS_FILE.read_text(encoding="utf-8"))
    chunks = [Chunk(**item) for item in raw_chunks]
    vectors = np.load(VECTORS_FILE)
    meta = json.loads(META_FILE.read_text(encoding="utf-8")) if META_FILE.exists() else {}
    return chunks, vectors, meta


def index_exists() -> bool:
    return CHUNKS_FILE.exists() and VECTORS_FILE.exists()


def clear_index() -> None:
    for path in (CHUNKS_FILE, VECTORS_FILE, META_FILE):
        if path.exists():
            path.unlink()
