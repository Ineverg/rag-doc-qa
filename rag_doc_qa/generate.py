from __future__ import annotations

import json
import os
import urllib.error
import urllib.request

from rag_doc_qa.config import LLM_PATH, REFUSAL_TEXT
from rag_doc_qa.retrieve import Hit
from rag_doc_qa.textutil import keyword_overlap, split_sentences

_LLM = None


def generate_answer(question: str, hits: list[Hit]) -> dict:
    context_hits = _supported_hits(hits) or hits[:3]
    citations = [
        {
            "source": hit.chunk.source,
            "page": hit.chunk.page,
            "location": hit.chunk.location,
            "score": round(hit.score, 4),
            "text": hit.chunk.text,
        }
        for hit in context_hits[:3]
    ]
    llm_text = _try_llm(question, context_hits[:3])
    if llm_text and _usable_answer(llm_text) and not _looks_like_refusal(llm_text) and _answer_supported(llm_text, context_hits):
        return {
            "answer": llm_text.strip(),
            "refused": False,
            "citations": citations,
            "generator": _generator_name(),
        }

    extractive = _extractive_answer(question, context_hits)
    if not extractive:
        payload = _refusal(citations, generator="extractive")
        if llm_text:
            payload["raw_model_output"] = llm_text
        return payload
    payload = {
        "answer": extractive,
        "refused": False,
        "citations": citations,
        "generator": "extractive" if not llm_text else "extractive-fallback",
    }
    if llm_text:
        payload["raw_model_output"] = llm_text
    return payload


def refusal_payload(hits: list[Hit] | None = None) -> dict:
    citations = []
    if hits:
        citations = [
            {
                "source": hit.chunk.source,
                "page": hit.chunk.page,
                "location": hit.chunk.location,
                "score": round(hit.score, 4),
                "text": hit.chunk.text,
            }
            for hit in hits[:3]
        ]
    return _refusal(citations, generator="retrieval-gate")


def _refusal(citations: list[dict], generator: str, raw: str | None = None) -> dict:
    payload = {
        "answer": REFUSAL_TEXT,
        "refused": True,
        "citations": citations,
        "generator": generator,
    }
    if raw:
        payload["raw_model_output"] = raw
    return payload


def _generator_name() -> str:
    if os.getenv("RAG_LLM_BASE_URL") and os.getenv("RAG_LLM_API_KEY"):
        return "openai-compatible"
    if LLM_PATH.exists():
        return "local-qwen2.5-0.5b"
    return "extractive"


def _try_llm(question: str, hits: list[Hit]) -> str | None:
    prompt = _build_prompt(question, hits)
    remote = _call_openai_compatible(prompt)
    if remote:
        return remote
    return _call_local_llm(prompt)


def _build_prompt(question: str, hits: list[Hit]) -> str:
    blocks = []
    for index, hit in enumerate(hits, start=1):
        blocks.append(f"[{index}] {hit.chunk.location}\n{hit.chunk.text}")
    context = "\n\n".join(blocks)
    return (
        "你是文档问答助手。只能根据下面资料回答问题。\n"
        "如果资料不足以回答，只输出：资料中没有找到足够依据，无法从已导入文档得到答案。\n"
        "请直接写出完整中文答案，不要只回复编号。不要编造资料中没有的事实。\n\n"
        f"资料：\n{context}\n\n"
        f"问题：{question}\n"
        "回答："
    )


def _call_openai_compatible(prompt: str) -> str | None:
    base_url = os.getenv("RAG_LLM_BASE_URL", "").rstrip("/")
    api_key = os.getenv("RAG_LLM_API_KEY", "")
    model = os.getenv("RAG_LLM_MODEL", "gpt-4o-mini")
    if not base_url or not api_key:
        return None
    payload = {
        "model": model,
        "temperature": 0,
        "messages": [
            {"role": "system", "content": "只根据给定资料回答，资料不足时明确说不知道。"},
            {"role": "user", "content": prompt},
        ],
    }
    request = urllib.request.Request(
        base_url + "/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            body = json.loads(response.read().decode("utf-8"))
        return body["choices"][0]["message"]["content"]
    except (urllib.error.URLError, KeyError, TimeoutError, json.JSONDecodeError):
        return None


def _call_local_llm(prompt: str) -> str | None:
    if not LLM_PATH.exists():
        return None
    llm = _get_local_llm()
    result = llm.create_chat_completion(
        messages=[
            {
                "role": "system",
                "content": "只根据用户提供的资料回答。资料不足时明确说无法从资料中得到答案。",
            },
            {"role": "user", "content": prompt},
        ],
        temperature=0.1,
        max_tokens=256,
    )
    return result["choices"][0]["message"]["content"]


def _get_local_llm():
    global _LLM
    if _LLM is None:
        from llama_cpp import Llama

        _LLM = Llama(
            model_path=str(LLM_PATH),
            n_ctx=2048,
            n_threads=max(os.cpu_count() or 4, 2),
            verbose=False,
        )
    return _LLM


def _supported_hits(hits: list[Hit]) -> list[Hit]:
    from rag_doc_qa.config import MIN_KEYWORD_OVERLAP, MIN_SCORE

    return [hit for hit in hits if hit.score >= MIN_SCORE and hit.overlap >= MIN_KEYWORD_OVERLAP]


def _usable_answer(text: str) -> bool:
    cleaned = text.strip()
    if len(cleaned) < 8:
        return False
    if cleaned.startswith("[") and "。" not in cleaned and "：" not in cleaned:
        return False
    return True


def _looks_like_refusal(text: str) -> bool:
    lowered = text.strip()
    markers = [
        REFUSAL_TEXT,
        "无法从",
        "没有找到足够依据",
        "资料中没有",
        "不知道",
        "无法回答",
        "未提及",
        "没有提到",
    ]
    return any(marker in lowered for marker in markers)


def _answer_supported(answer: str, hits: list[Hit]) -> bool:
    joined = "\n".join(hit.chunk.text for hit in hits)
    if keyword_overlap(answer, joined) >= 0.25:
        return True
    sentences = split_sentences(answer)
    return any(keyword_overlap(sentence, joined) >= 0.35 for sentence in sentences)


def _extractive_answer(question: str, hits: list[Hit]) -> str | None:
    scored: list[tuple[float, str, Hit]] = []
    for hit in hits:
        for sentence in split_sentences(hit.chunk.text):
            score = keyword_overlap(question, sentence)
            if score <= 0:
                continue
            scored.append((score + hit.score * 0.05, sentence, hit))
    scored.sort(key=lambda item: item[0], reverse=True)
    picked: list[str] = []
    used = set()
    for score, sentence, hit in scored:
        if score < 0.2:
            continue
        if sentence in used:
            continue
        picked.append(f"{sentence}（引用：{hit.chunk.location}）")
        used.add(sentence)
        if len(picked) >= 2:
            break
    if not picked:
        return None
    return "根据检索到的资料：\n" + "\n".join(picked)
