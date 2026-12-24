# RAG 文档问答系统

本地可运行的文档问答项目：导入文档后，先切分并向量化，再检索相关片段，最后生成回答并给出引用。检索不到依据时，系统会明确说明无法从资料中得到答案。

本仓库是重新实现的个人项目，用于演示完整 RAG 链路。请先阅读 [GOAL.md](GOAL.md)。

## 环境

- Windows / macOS / Linux
- Python 3.11 或更高版本（本机开发使用 Python 3.13）
- 首次运行需要联网下载嵌入模型和本地生成模型
- 不需要单独的云端 API Key。默认使用：
  - 嵌入：`BAAI/bge-small-zh-v1.5`（FastEmbed / ONNX）
  - 生成：`Qwen/Qwen2.5-0.5B-Instruct-GGUF` 的 `qwen2.5-0.5b-instruct-q4_k_m.gguf`
- 如果设置了 `RAG_LLM_BASE_URL` 和 `RAG_LLM_API_KEY`，生成阶段会优先调用兼容 OpenAI 的接口
- 如果本地生成模型尚未下载，系统会退回到只根据检索片段抽取句子的回答方式

## 安装

在仓库根目录执行：

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -U pip
pip install -r requirements.txt
pip install -e .
python scripts\download_llm.py
```

macOS / Linux 把激活命令换成 `source .venv/bin/activate`。

`llama-cpp-python` 使用 CPU 预编译包。如果当前平台没有对应 wheel，可先设置：

```powershell
pip install llama-cpp-python --extra-index-url https://abetlen.github.io/llama-cpp-python/whl/cpu
```

## 示例文档

仓库自带两份虚构示例，不来自其他项目：

- `samples/qinghe-library.md`：青禾社区图书室服务手册
- `samples/qinghe-library.pdf`：同一手册的 PDF 版本
- `samples/qinghe-workshop.md`：青禾社区手作坊须知

如果需要重新生成 PDF：

```powershell
python scripts\make_sample_pdf.py
```

生成脚本会把示例 Markdown 写成可复制文本的 PDF，不依赖把整份中文字体文件打进仓库。

## 启动

导入示例文档并提问：

```powershell
python -m rag_doc_qa ingest samples
python -m rag_doc_qa ask "图书室周末几点开门？"
```

启动演示页面：

```powershell
python -m rag_doc_qa serve
```

浏览器打开 [http://127.0.0.1:8000](http://127.0.0.1:8000)。页面可以上传 PDF / Markdown / TXT，也可以直接对已导入文档提问。

本地接口：

- `GET /api/status`：查看当前索引
- `POST /api/ingest-samples`：重新导入示例文档
- `POST /api/upload`：上传文件并重建索引
- `POST /api/ask`：JSON `{"question":"..."}`，返回答案、是否拒答和引用片段

## 测试

自建题集在 `tests/qa_cases.json`，包含文档内问题、改写问题和文档外问题。运行：

```powershell
python tests\run_qa.py
```

脚本会重新导入 `samples/`，逐题实际调用问答链路，并把结果写到：

- `tests/RESULTS.md`：可读的命中/失败记录
- `tests/qa_results.json`：完整原始结果
- `outputs/qa_results.json`：同一次运行的本地副本

命中规则：

- 文档内问题：不能拒答，必须给出引用，回答中要出现预设关键词
- 文档外问题：必须返回“资料中没有找到足够依据，无法从已导入文档得到答案。”

这些记录只描述本仓库自己跑出来的题集结果，不代表通用召回率或准确率。

## 链路说明

1. 读取 PDF / Markdown / TXT。PDF 按页抽取文本。
2. 先按标题切成小节，超长小节再按固定长度切分，并保留文件名和页码。
3. 用中文嵌入模型把片段变成向量，写入 `data/index/`。
4. 提问时计算问题向量，取最相近的若干片段。
5. 相似度和关键词重合都不够，或问题中的关键说法在资料里基本找不到时，直接拒答。
6. 有依据时，把检索片段交给生成模型，并在页面上展示引用位置和原文。

答不准时建议按这个顺序检查：文档有没有抽出文本、切分是否把答案拆散、检索片段是否相关、生成是否脱离了引用原文。
