from __future__ import annotations

from pathlib import Path

from rag_doc_qa.chunking import split_pages
from rag_doc_qa.config import SAMPLE_DIR, UPLOAD_DIR
from rag_doc_qa.embeddings import embed_passages
from rag_doc_qa.generate import generate_answer, refusal_payload
from rag_doc_qa.loaders import iter_document_paths, load_document
from rag_doc_qa.retrieve import has_support, retrieve
from rag_doc_qa.store import index_exists, save_index


def ingest_paths(paths: list[Path]) -> dict:
    pages = []
    sources: list[str] = []
    for path in paths:
        loaded = load_document(path)
        if not loaded:
            continue
        pages.extend(loaded)
        sources.append(path.name)
    if not pages:
        raise ValueError("没有读到可用文本。扫描件 PDF 需要先转成可复制文本。")
    chunks = split_pages(pages)
    vectors = embed_passages([chunk.text for chunk in chunks])
    save_index(chunks, vectors, sources)
    return {
        "sources": sources,
        "page_count": len(pages),
        "chunk_count": len(chunks),
    }


def ingest_target(target: Path) -> dict:
    paths = iter_document_paths(target)
    if not paths:
        raise ValueError(f"在 {target} 中没有找到 PDF / Markdown / TXT 文件。")
    return ingest_paths(paths)


def ensure_sample_index() -> dict | None:
    if index_exists():
        return None
    if not SAMPLE_DIR.exists():
        return None
    return ingest_target(SAMPLE_DIR)


def ask(question: str) -> dict:
    question = question.strip()
    if not question:
        raise ValueError("问题不能为空。")
    if not index_exists():
        ensure_sample_index()
    hits = retrieve(question)
    if not has_support(question, hits):
        payload = refusal_payload(hits)
        payload["question"] = question
        payload["hits"] = _hit_dicts(hits)
        return payload
    payload = generate_answer(question, hits)
    payload["question"] = question
    payload["hits"] = _hit_dicts(hits)
    return payload


def save_upload(filename: str, data: bytes) -> Path:
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    safe_name = Path(filename).name
    path = UPLOAD_DIR / safe_name
    path.write_bytes(data)
    return path


def _hit_dicts(hits) -> list[dict]:
    return [
        {
            "location": hit.chunk.location,
            "source": hit.chunk.source,
            "page": hit.chunk.page,
            "score": round(hit.score, 4),
            "overlap": round(hit.overlap, 4),
            "text": hit.chunk.text,
        }
        for hit in hits
    ]
