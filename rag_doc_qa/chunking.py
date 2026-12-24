from __future__ import annotations

import re
from dataclasses import asdict, dataclass

from rag_doc_qa.config import CHUNK_OVERLAP, CHUNK_SIZE
from rag_doc_qa.loaders import SourcePage


@dataclass
class Chunk:
    chunk_id: str
    source: str
    page: int | None
    path: str
    text: str
    start: int
    end: int

    def to_dict(self) -> dict:
        return asdict(self)

    @property
    def location(self) -> str:
        if self.page is None:
            return f"{self.source} · 片段 {self.chunk_id}"
        return f"{self.source} · 第 {self.page} 页 · 片段 {self.chunk_id}"


_HEADING_RE = re.compile(r"(?m)^#{1,6}\s+")
_SPLIT_RE = re.compile(r"\n{2,}")


def split_pages(pages: list[SourcePage]) -> list[Chunk]:
    chunks: list[Chunk] = []
    for page in pages:
        page_chunks = _split_text(page.text)
        for index, (start, end, text) in enumerate(page_chunks, start=1):
            page_label = f"p{page.page}" if page.page is not None else "p0"
            chunks.append(
                Chunk(
                    chunk_id=f"{page.source}:{page_label}:{index}",
                    source=page.source,
                    page=page.page,
                    path=page.path,
                    text=text,
                    start=start,
                    end=end,
                )
            )
    return chunks


def _split_text(text: str) -> list[tuple[int, int, str]]:
    cleaned = text.replace("\r\n", "\n").strip()
    if not cleaned:
        return []

    sections = _split_by_heading(cleaned)
    merged: list[tuple[int, int, str]] = []
    for start, piece in sections:
        merged.extend(_window(start, piece))
    return merged


def _split_by_heading(text: str) -> list[tuple[int, str]]:
    matches = list(_HEADING_RE.finditer(text))
    if not matches:
        return _split_by_blank(text)

    sections: list[tuple[int, str]] = []
    if matches[0].start() > 0:
        preface = text[: matches[0].start()].strip()
        if preface:
            sections.append((0, preface))
    for index, match in enumerate(matches):
        start = match.start()
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        piece = text[start:end].strip()
        if piece:
            sections.append((start, piece))
    return sections


def _split_by_blank(text: str) -> list[tuple[int, str]]:
    blocks: list[tuple[int, str]] = []
    cursor = 0
    for block in _SPLIT_RE.split(text):
        piece = block.strip()
        if not piece:
            continue
        start = text.find(piece, cursor)
        if start < 0:
            start = cursor
        blocks.append((start, piece))
        cursor = start + len(piece)
    return blocks or [(0, text)]


def _window(start: int, text: str) -> list[tuple[int, int, str]]:
    if len(text) <= CHUNK_SIZE:
        return [(start, start + len(text), text)]
    parts: list[tuple[int, int, str]] = []
    step = max(CHUNK_SIZE - CHUNK_OVERLAP, 1)
    offset = 0
    while offset < len(text):
        piece = text[offset : offset + CHUNK_SIZE].strip()
        if piece:
            parts.append((start + offset, start + offset + len(piece), piece))
        if offset + CHUNK_SIZE >= len(text):
            break
        offset += step
    return parts
