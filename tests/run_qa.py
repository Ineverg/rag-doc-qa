"""Run the self-built QA set and write a real result record."""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from rag_doc_qa.config import OUTPUT_DIR, REFUSAL_TEXT, SAMPLE_DIR
from rag_doc_qa.pipeline import ask, ingest_target

CASES_PATH = ROOT / "tests" / "qa_cases.json"
SHANGHAI = timezone(timedelta(hours=8))


def is_hit(case: dict, result: dict) -> tuple[bool, str]:
    refused = bool(result.get("refused"))
    answer = result.get("answer") or ""
    citations = result.get("citations") or []
    if case["expect_refuse"]:
        if refused and REFUSAL_TEXT in answer:
            return True, "拒答符合预期"
        return False, "文档外问题没有拒答，或拒答文本不符合约定"
    if refused:
        return False, "文档内问题被拒答"
    if not citations:
        return False, "文档内问题没有给出引用"
    missing = [item for item in case.get("must_include", []) if item not in answer]
    if missing:
        return False, "回答未包含预期关键词: " + "、".join(missing)
    return True, "命中"


def main() -> int:
    cases = json.loads(CASES_PATH.read_text(encoding="utf-8"))
    ingest_info = ingest_target(SAMPLE_DIR)
    rows = []
    hits = 0
    for case in cases:
        result = ask(case["question"])
        ok, reason = is_hit(case, result)
        hits += int(ok)
        rows.append(
            {
                "id": case["id"],
                "split": case["split"],
                "question": case["question"],
                "expect_refuse": case["expect_refuse"],
                "hit": ok,
                "reason": reason,
                "refused": result.get("refused"),
                "answer": result.get("answer"),
                "generator": result.get("generator"),
                "citations": [
                    {
                        "location": item.get("location"),
                        "score": item.get("score"),
                        "text": item.get("text"),
                    }
                    for item in (result.get("citations") or [])
                ],
                "top_hits": result.get("hits") or [],
            }
        )
        mark = "HIT" if ok else "MISS"
        print(f"{case['id']} {mark} {case['question']} -> {reason}")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(SHANGHAI).strftime("%Y-%m-%d %H:%M:%S %z")
    summary = {
        "ran_at": stamp,
        "timezone": "Asia/Shanghai",
        "ingest": ingest_info,
        "total": len(cases),
        "hits": hits,
        "misses": len(cases) - hits,
        "results": rows,
    }
    json_path = OUTPUT_DIR / "qa_results.json"
    json_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    committed_json = ROOT / "tests" / "qa_results.json"
    committed_json.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")

    fail_rows = [row for row in rows if not row["hit"]]
    md_lines = [
        "# 问答测试记录",
        "",
        f"- 运行时间：{stamp}（Asia/Shanghai）",
        f"- 导入来源：{', '.join(ingest_info.get('sources', []))}",
        f"- 片段数：{ingest_info.get('chunk_count')}",
        f"- 题数：{len(cases)}",
        f"- 命中：{hits}",
        f"- 未命中：{len(cases) - hits}",
        "",
        "命中规则：文档内问题必须给出未拒答的回答、带引用，并包含预设关键词；文档外问题必须返回约定拒答文本。这些数字只描述本次自建题集，不是召回率或准确率宣传指标。",
        "",
        "## 全部结果",
        "",
        "| 编号 | 类型 | 问题 | 结果 | 说明 |",
        "| --- | --- | --- | --- | --- |",
    ]
    for row in rows:
        md_lines.append(
            f"| {row['id']} | {row['split']} | {row['question']} | {'命中' if row['hit'] else '未命中'} | {row['reason']} |"
        )
    md_lines.extend(["", "## 失败样例", ""])
    if not fail_rows:
        md_lines.append("本次运行没有失败样例。")
    for row in fail_rows:
        md_lines.extend(
            [
                f"### {row['id']} {row['question']}",
                "",
                f"- 说明：{row['reason']}",
                f"- 是否拒答：{row['refused']}",
                f"- 生成方式：{row['generator']}",
                f"- 回答：{row['answer']}",
                "",
            ]
        )
        for hit in row["top_hits"][:3]:
            md_lines.append(
                f"- 检索：{hit.get('location')} score={hit.get('score')} overlap={hit.get('overlap')}"
            )
        md_lines.append("")
    md_path = ROOT / "tests" / "RESULTS.md"
    md_path.write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    print(f"wrote {json_path}")
    print(f"wrote {committed_json}")
    print(f"wrote {md_path}")
    print(f"hits {hits}/{len(cases)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
