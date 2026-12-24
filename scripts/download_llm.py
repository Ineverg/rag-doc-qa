"""Download the local generation model used by default."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from huggingface_hub import hf_hub_download

from rag_doc_qa.config import LLM_FILENAME, LLM_REPO, MODEL_DIR


def main() -> None:
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    path = hf_hub_download(
        repo_id=LLM_REPO,
        filename=LLM_FILENAME,
        local_dir=str(MODEL_DIR),
    )
    print(path)


if __name__ == "__main__":
    main()
