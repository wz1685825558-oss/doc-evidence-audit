# AI-chat to evidence audit: a real-document pilot

A maintainer-authored, provider-independent demonstration of handing document
claims from an AI chat into the local auditor. **No Gemini or GPT API was called;
this is a representative pasted response, not a measured model accuracy
evaluation or independent adoption.** It is intentionally small so developers
and students can reproduce it and understand what needs review.

## 1. Read the source and prepare a handoff

Source: NASA, [Webb Space Telescope Launch Media Kit](https://science.nasa.gov/wp-content/uploads/2024/08/webbmediakit.pdf)
(52 physical PDF pages, pre-launch publication). Download the original to your
local machine as `webb.pdf`; the complete PDF is not redistributed here.
The version used on 2027-01-02 had SHA-256:

`a7b6898ee1df1af202d91ee9ecb57c3866fc95760521e0edf9a9b6acd41db054`

The same workflow can be used with an AI chat that has already read an authorized
PDF, including Gemini, ChatGPT, or another model. Ask it for structured evidence
using the [evidence extraction prompt](../../AI_EVIDENCE_PROMPT.md), with document
ID `webb`. The local tool does not upload documents to the model.

For the pilot, use the supplied [claims.md](claims.md), containing one complete JSON
code block with five manually prepared contrasting claims, including wrong page,
wrong number and a correct claim that the current unit lexer cannot certify.
The short excerpts are from physical pages 10, 20 and 39.

## 2. Audit the copied response

Install the project from its root:

```sh
python -m pip install .
python -m doc_evidence audit examples/handoff_pilot/claims.md -s webb=webb.pdf -o audit.json
python examples/handoff_pilot/verify.py audit.json
python -m doc_evidence audit examples/handoff_pilot/claims.md -s webb=webb.pdf --format html -o audit.html
```

Use `py` instead of `python` on Windows if necessary. Open the HTML file locally.
Audit exit code **2 is expected**, not an installation error. The output files must
not already exist. `verify.py` checks the frozen expected verdicts and PDF hash.
The auditor supports the standalone Markdown input from v0.3.1; v0.3.0 required raw JSON.

| Claim ID | Expected outcome | Why |
| --- | --- | --- |
| fold | lexical pass | The supplied quotation occurs on the cited physical page. |
| light | lexical pass | Another exact quotation matches its cited physical page. |
| wrong-page | review | The same quotation exists on physical page 39, not page 10. |
| wrong-value | review | The claim says 16%, while the quoted source contains 15%. |
| manual-review | review | The source supports the quoted dimension, but the current numeric vocabulary does not certify the full unit spelling `meters`. |

The last case is important: **review does not mean false**. A literal pass also does
not establish entailment, completeness, or truth. A future model may interpret the
same source differently; manually check the source context before trusting the result.

## 3. Optional handoff to a second model

After reviewing `audit.html`, send a second model only the small claim evidence and
the audit statuses you need, rather than another full PDF, if that meets your task.
Instruct it to mark review-needed and uncited claims as uncertain and ask you to
supply the relevant physical pages when more evidence is needed. This can reduce
duplicated reading; token savings depend on the model and workflow and have not
been measured here. Never send private quotations to an unauthorized destination.

## 中文简明用法

1. 让已读 PDF 的 AI 按项目提示词给出 JSON 主张、原文引句和物理页码。
2. 将 JSON 或单独一个 JSON 代码块保存为 UTF-8 文本，再用上述命令本地核查。
3. 打开报告后，仅把需要的主张、证据和核查状态交给第二个 AI；有争议就返回原 PDF。
4. 这里的五个案例由维护者编写，用公开 NASA PDF 验证交接流程；不是 Gemini 或 GPT 实测，也不是外部用户反馈、真实准确率或节省额度的实测。
