from __future__ import annotations

import re

_ASCII_RE = re.compile(r"[A-Za-z0-9]+(?:[.:/-][A-Za-z0-9]+)*")
_CJK_RE = re.compile(r"[\u4e00-\u9fff]+")
_STOP_BIGRAMS = {
    "什么",
    "多少",
    "怎么",
    "如何",
    "哪些",
    "哪个",
    "可以",
    "是否",
    "一下",
    "请问",
}


def tokens(text: str) -> list[str]:
    return content_tokens(text)


def content_tokens(text: str) -> list[str]:
    units: list[str] = []
    units.extend(item.lower() for item in _ASCII_RE.findall(text))
    for block in _CJK_RE.findall(text):
        if len(block) == 1:
            units.append(block)
            continue
        for index in range(len(block) - 1):
            gram = block[index : index + 2]
            if gram not in _STOP_BIGRAMS:
                units.append(gram)
    return units


def keyword_overlap(question: str, passage: str) -> float:
    q_tokens = content_tokens(question)
    if not q_tokens:
        return 0.0
    p_set = set(content_tokens(passage))
    hit = sum(1 for item in q_tokens if item in p_set)
    return hit / len(q_tokens)


def split_sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[。！？；\n])", text)
    return [part.strip() for part in parts if part.strip()]
