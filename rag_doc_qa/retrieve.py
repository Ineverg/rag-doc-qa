from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from rag_doc_qa.chunking import Chunk
from rag_doc_qa.config import MIN_CORPUS_COVERAGE, MIN_KEYWORD_OVERLAP, MIN_SCORE, TOP_K
from rag_doc_qa.embeddings import embed_query
from rag_doc_qa.store import load_index
from rag_doc_qa.textutil import content_tokens, keyword_overlap


@dataclass
class Hit:
    chunk: Chunk
    score: float
    overlap: float


def retrieve(question: str, top_k: int = TOP_K) -> list[Hit]:
    chunks, vectors, _meta = load_index()
    if not chunks:
        return []
    query = embed_query(question)
    scores = vectors @ query
    order = np.argsort(-scores)[: max(top_k, 1)]
    hits: list[Hit] = []
    for index in order:
        chunk = chunks[int(index)]
        hits.append(
            Hit(
                chunk=chunk,
                score=float(scores[int(index)]),
                overlap=keyword_overlap(question, chunk.text),
            )
        )
    return hits


def corpus_coverage(question: str) -> float:
    chunks, _vectors, _meta = load_index()
    question_tokens = content_tokens(question)
    if not question_tokens:
        return 0.0
    corpus_tokens: set[str] = set()
    for chunk in chunks:
        corpus_tokens.update(content_tokens(chunk.text))
    present = sum(1 for token in question_tokens if token in corpus_tokens)
    return present / len(question_tokens)


def has_support(question: str, hits: list[Hit]) -> bool:
    if not hits:
        return False
    if corpus_coverage(question) < MIN_CORPUS_COVERAGE:
        return False
    best = hits[0]
    if best.score < MIN_SCORE:
        return False
    supported = [
        hit
        for hit in hits
        if hit.score >= MIN_SCORE and hit.overlap >= MIN_KEYWORD_OVERLAP
    ]
    return bool(supported)
