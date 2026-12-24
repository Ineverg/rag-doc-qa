"""Generate the sample PDF from the Markdown handbook."""

from __future__ import annotations

import html
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pymupdf

SOURCE = ROOT / "samples" / "qinghe-library.md"
TARGET = ROOT / "samples" / "qinghe-library.pdf"


def main() -> int:
    text = SOURCE.read_text(encoding="utf-8")
    body = html.escape(text)
    markup = (
        "<div style='font-family: sans-serif; font-size: 12px; line-height: 1.45; "
        "white-space: pre-wrap;'>"
        f"{body}</div>"
    )
    doc = pymupdf.open()
    page = doc.new_page(width=595, height=842)
    spare_height, scale = page.insert_htmlbox(pymupdf.Rect(50, 50, 545, 792), markup)
    if scale < 1:
        doc.close()
        raise RuntimeError("示例 PDF 内容超出一页，请缩短示例文档后再生成。")
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    doc.subset_fonts()
    doc.save(TARGET, garbage=4, deflate=True)
    doc.close()
    print(f"wrote {TARGET} spare_height={spare_height:.1f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
