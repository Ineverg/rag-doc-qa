from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from rag_doc_qa.config import SAMPLE_DIR, SUPPORTED_SUFFIXES
from rag_doc_qa.pipeline import ask, ensure_sample_index, ingest_paths, ingest_target, save_upload
from rag_doc_qa.store import index_exists, load_index

STATIC_DIR = Path(__file__).resolve().parent / "static"

app = FastAPI(title="RAG 文档问答", version="0.1.0")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


class AskRequest(BaseModel):
    question: str


@app.on_event("startup")
def _startup() -> None:
    ensure_sample_index()


@app.get("/")
def home() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/status")
def status() -> dict:
    if not index_exists():
        return {"ready": False, "chunk_count": 0, "sources": []}
    _chunks, _vectors, meta = load_index()
    return {
        "ready": True,
        "chunk_count": meta.get("chunk_count", 0),
        "sources": meta.get("sources", []),
    }


@app.post("/api/ask")
def api_ask(payload: AskRequest) -> dict:
    try:
        return ask(payload.question)
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/ingest-samples")
def ingest_samples() -> dict:
    try:
        return ingest_target(SAMPLE_DIR)
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/upload")
async def upload(files: list[UploadFile] = File(...)) -> dict:
    saved: list[Path] = []
    for item in files:
        suffix = Path(item.filename or "").suffix.lower()
        if suffix not in SUPPORTED_SUFFIXES:
            raise HTTPException(status_code=400, detail=f"不支持的文件格式: {item.filename}")
        data = await item.read()
        saved.append(save_upload(item.filename or "upload.txt", data))
    try:
        result = ingest_paths(saved)
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    result["uploaded"] = [path.name for path in saved]
    return result
