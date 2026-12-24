from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pymupdf

from rag_doc_qa.config import SUPPORTED_SUFFIXES


@dataclass
class SourcePage:
    source: str
    page: int | None
    text: str
    path: str


def iter_document_paths(target: Path) -> list[Path]:
    if target.is_file():
        return [target] if target.suffix.lower() in SUPPORTED_SUFFIXES else []
    paths: list[Path] = []
    for path in sorted(target.rglob("*")):
        if path.is_file() and path.suffix.lower() in SUPPORTED_SUFFIXES:
            paths.append(path)
    return paths


def load_document(path: Path) -> list[SourcePage]:
    suffix = path.suffix.lower()
    if suffix not in SUPPORTED_SUFFIXES:
        raise ValueError(f"不支持的文件格式: {path.suffix}")
    if suffix == ".pdf":
        return _load_pdf(path)
    text = path.read_text(encoding="utf-8")
    return [
        SourcePage(
            source=path.name,
            page=None,
            text=text.strip(),
            path=str(path),
        )
    ]


def _load_pdf(path: Path) -> list[SourcePage]:
    pages: list[SourcePage] = []
    with pymupdf.open(path) as doc:
        for index, page in enumerate(doc, start=1):
            text = page.get_text("text").replace("\xa0", " ").strip()
            if not text:
                continue
            pages.append(
                SourcePage(
                    source=path.name,
                    page=index,
                    text=text,
                    path=str(path),
                )
            )
    return pages
