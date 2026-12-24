from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
INDEX_DIR = DATA_DIR / "index"
UPLOAD_DIR = DATA_DIR / "uploads"
SAMPLE_DIR = ROOT / "samples"
MODEL_DIR = ROOT / "models"
OUTPUT_DIR = ROOT / "outputs"

EMBED_MODEL = "BAAI/bge-small-zh-v1.5"
EMBED_CACHE = MODEL_DIR / "fastembed"

LLM_REPO = "Qwen/Qwen2.5-0.5B-Instruct-GGUF"
LLM_FILENAME = "qwen2.5-0.5b-instruct-q4_k_m.gguf"
LLM_PATH = MODEL_DIR / LLM_FILENAME

CHUNK_SIZE = 420
CHUNK_OVERLAP = 80
TOP_K = 4
MIN_SCORE = 0.45
MIN_KEYWORD_OVERLAP = 0.22
MIN_CORPUS_COVERAGE = 0.28

REFUSAL_TEXT = "资料中没有找到足够依据，无法从已导入文档得到答案。"
SUPPORTED_SUFFIXES = {".pdf", ".md", ".txt"}
