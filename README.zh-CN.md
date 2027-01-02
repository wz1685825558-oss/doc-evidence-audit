# Doc Evidence Audit · AI 文档证据核查引擎

**不是只检查页码，而是核对 AI 引用是否真的在原文中出现。**

[在线演示](https://wz1685825558-oss.github.io/doc-evidence-audit/) · [真实公开 PDF 评测](real_evaluation/README.md) · [RAG 集成示例](examples/rag_integration.py) · [AI 对话交接试点](examples/handoff_pilot/README.md)

适合 AI 学习、研究笔记、RAG 开发、智能体文档审阅工作流。工具完全本地运行，
无需 API Key，不上传 PDF，也不需要下载大模型。本项目只核查**字面证据**，
不会宣称任何主张是真实或已被语义证实。

## 功能

- 核对真实 PDF 物理页码和原文引句，若引用在其他页则报告可能的正确页码。
- 检测截断数字、不正确的百分比、币种、数量级和不支持的数字格式。
- 自动检查主张正文中的数字，即使 AI 没有提供可选的数字列表。
- 核对数字必须出现在匹配的引用中，不能拿同一页无关数字来充当证据。
- 支持中英文、全角字符、PDF 或逐页 JSON，生成可查看的 HTML 和 JSON 报告。
- 提供 68 个手工标记的合成中英文案例，包括正确、错误及故意制造的混淆项。

## Windows 快速演示

安装 Python 3.10+，进入项目文件夹：

```powershell
py -m pip install .
py -m doc_evidence audit examples/claims.json --source demo=examples/chinese-demo.pdf --format html -o report.html
```

双击 `report.html`，可以看到证据检查通过和需要人工复核的项目。
示例故意放入了错误页码、单位和遗漏数字列表的错误答案，退出码 2 是正常结果。

## 验证你自己的 PDF

1. 将生成答案的 AI 的输出整理为 JSON（使用 [提示词](AI_EVIDENCE_PROMPT.md)）。
   v0.3.1 起也可直接复制一个完整 Markdown JSON 代码块，保存为 UTF-8 文本。
   不接受代码块之外的说明或多个代码块，避免悄悄遗漏内容。
2. 把原始 PDF 与 JSON 放在本地文件夹中，并给原始 PDF 指定一个 ID。
3. 运行：

```powershell
py -m doc_evidence audit claims.json -s report=你的文件.pdf --format html -o audit.html
```

若多个文件，重复传入 `-s report=文件一.pdf -s annex=文件二.pdf`。
引用页码指从 1 开始的 PDF 物理页码，而不是页脚印刷页码。

## 如何理解结果

- `evidence_checks_pass`：字面证据和可识别数字检查通过，不代表结论正确。
- `review_required`：需要人工核对，例如页码错误、原文不匹配、
  数值缺失或不支持的格式。
- `wrong_page`：引句在其他页出现，报告给出可能的正确页码。
- `quote_truncates_token`：只匹配到单词或数字的一部分。
- `quote_not_found`：没有找到相同字面引句；可能是改写或 OCR 问题。
- `unreadable_page`：无提取文本，需对照原文或 OCR。

## 测试与评测

```powershell
py -m unittest discover -s tests -v
py benchmarks/run.py
```

评测为合成开发用数据，不是对真实未知资料的独立准确率验证。项目还很早期，
希望后续通过更多获得授权的真实文档来发现提取和证据核查问题。

## 限制

真实引句仍可能被 AI 曲解；语义、因果、时间范围、上下文限定、跨单位换算及数学
推导需要额外核查。扫描 PDF、复杂表格和公式也可能无法提取。工具不会将缺失证据
误称为结论一定错误。HTML 报告含有用户原文，分享前请注意隐私及版权。
