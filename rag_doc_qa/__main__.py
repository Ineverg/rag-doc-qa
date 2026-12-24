from __future__ import annotations

import argparse
import json
from pathlib import Path

from rag_doc_qa.config import SAMPLE_DIR
from rag_doc_qa.pipeline import ask, ingest_target


def main() -> None:
    parser = argparse.ArgumentParser(description="本地 RAG 文档问答")
    sub = parser.add_subparsers(dest="command", required=True)

    ingest_parser = sub.add_parser("ingest", help="导入文档并建立索引")
    ingest_parser.add_argument("target", nargs="?", default=str(SAMPLE_DIR))

    ask_parser = sub.add_parser("ask", help="对已导入文档提问")
    ask_parser.add_argument("question")

    serve_parser = sub.add_parser("serve", help="启动本地演示页面")
    serve_parser.add_argument("--host", default="127.0.0.1")
    serve_parser.add_argument("--port", type=int, default=8000)

    args = parser.parse_args()
    if args.command == "ingest":
        result = ingest_target(Path(args.target))
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return
    if args.command == "ask":
        result = ask(args.question)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return
    if args.command == "serve":
        import uvicorn

        uvicorn.run("rag_doc_qa.server:app", host=args.host, port=args.port, reload=False)


if __name__ == "__main__":
    main()
