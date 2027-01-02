# Doc Evidence Audit

**Check the evidence behind AI document answers, not just whether a page exists.**

A model-independent, local Python CLI and SDK for auditing physical-page references,
literal quotes, and numeric evidence in AI-generated summaries and research notes.
An explicit JSON contract makes it easy to integrate into RAG pipelines, document
review, CI, and agent tools without a paid model or network service.

[中文说明](README.zh-CN.md) · [Browser demo](https://wz1685825558-oss.github.io/doc-evidence-audit/) · [Real-PDF evaluation](real_evaluation/README.md) · [AI-chat handoff pilot](examples/handoff_pilot/README.md) · [Schema](claims.schema.json) · [Benchmark](benchmarks/README.md)

> This is a lexical evidence auditor, **not an AI fact checker**. A quote can be
> real and still be irrelevant, contradictory, or misinterpreted. The tool never
> labels a claim true. Passing checks only establishes the documented evidence
> signals.

## What makes this useful?

- Resolve an exact quote to the cited physical page; suggest alternate physical
  pages if the quote exists elsewhere.
- Reject partial words, numeric substrings, malformed thousands separators, and
  unsupported number formats. Preserve decimal values and signs; distinguish
  units and percentage points from percentages. Do not guess conversion factors.
- Check numeric literals automatically in claim text, even when the source AI
  omits the optional numeric list. Only literals within successfully matched
  evidence spans qualify, not arbitrary values elsewhere on a page.
- Support Chinese/English text normalization, page-addressable JSON and real PDFs.
- Provide deterministic JSON and a standalone HTML report, including file hashes,
  source page coverage warnings, normalized offsets, and explicit limitations.
- Provide a labelled, reproducible synthetic bilingual benchmark with a
  page-existence baseline, plus regression tests. No benchmark API credentials.

## Quick start

Python 3.10+:

```sh
python -m pip install .
python -m doc_evidence audit examples/claims.json --source demo=examples/chinese-demo.pdf --format html -o report.html
```

Open `report.html` in your browser. The example intentionally includes failing
cases (wrong page, wrong unit and unlisted wrong numeric claim). An exit code of
2 is expected. The PDF and the claims are fictional examples.

Use `py -m pip install .` and `py -m doc_evidence ...` on Windows if needed.
The installed command is also `doc-evidence`.

### Audit your own documents

1. Ask the AI that produced the claims to return structured evidence using
   [the prompt](AI_EVIDENCE_PROMPT.md). Save its output as a UTF-8 JSON file, or
   copy just one complete Markdown JSON block into a text file (v0.3.1+).
   Do not include surrounding prose; the input reader rejects ambiguous content.
2. Collect the original PDFs you are allowed to use. Assign each a short stable ID.
   The physical page numbers start at 1, including covers and blank pages.
3. Run the audit locally. You may specify multiple sources.

```sh
doc-evidence audit claims.json -s report=report.pdf -s annex=annex.pdf -o audit.json
doc-evidence audit claims.json -s report=report.pdf -s annex=annex.pdf --format html -o audit.html
```

JSON schema example:

```json
{
  "schema": "doc-evidence-claims/1",
  "claims": [{
    "id": "c1",
    "statement": "合格率为85.5%。",
    "citations": [{
      "document": "report",
      "page": 1,
      "quote": "虚构研究：合格率为85.5%，预算为12.5万元。",
      "numbers": ["85.5%"]
    }]
  }]
}
```

The optional `numbers` list checks additional numeric literals in that quote.
Recognized numbers in `statement` are checked automatically across matched quotes.
Unsupported numeric-looking fragments (e.g. dates, identifiers, scientific
notation) are flagged for human review rather than silently ignored.

PDF extraction uses pypdf. For other parsers, create `pages.json`:

```json
{"schema": "doc-evidence-pages/1", "pages": ["physical page one", "physical page two", ""]}
```

The empty string marks a page without extractable text. Pass
`--source report=pages.json`. The hash is of that JSON file, not the original PDF,
so retain upstream provenance if using external OCR or parsers.

### Library use

```python
from pathlib import Path
from doc_evidence.engine import audit
from doc_evidence.loaders import load_document

source = load_document("demo", Path("examples/chinese-demo.pdf"))
report = audit({
    "schema": "doc-evidence-claims/1",
    "claims": [{
        "id": "c1", "statement": "合格率为85.5%。",
        "citations": [{"document": "demo", "page": 1,
                       "quote": "虚构研究：合格率为85.5%，预算为12.5万元。"}]
    }]
}, {"demo": source})
assert report["summary"]["review_required"] == 0
```

### Outcome and CI behavior

| Result | Meaning |
|---|---|
| evidence_checks_pass | All supplied quotation and numeric checks passed; not a semantic truth verdict |
| review_required | At least one check failed or needs manual review |
| quote_matched | Literal found on cited physical page, after documented normalization |
| wrong_page | Complete quote found on another physical page; locations reported |
| quote_truncates_token | Only a substring cutting an ASCII word or known numeric token matched |
| quote_not_found | No normalized literal match |
| unreadable_page | No text could be extracted from cited page |
| page_out_of_range / unknown_document / quote_too_short | Source, page, or quotation cannot establish evidence |

If the source AI declares omitted/unverified statements in `metadata.unverified`, the report shows them separately and returns review-needed. The tool cannot detect undeclared omissions.

Exit codes: 0 all lexical checks pass; 2 review needed; 1 malformed input or
operational error. Output paths must be new (existing reports are not overwritten).
No file is uploaded or sent anywhere by the tool.

## Benchmark and tests

```sh
python -m unittest discover -s tests -v
python benchmarks/run.py
```

The separate real public-PDF post-development evaluation includes 24 manual contrastive checks across NIST, NASA, and CFPB files. See the [methodology and before/after results](real_evaluation/README.md), including one failure found and fixed. It is not independent validation.

The synthetic development benchmark contains deliberately contrasting correct and
incorrect references, including Chinese units, unsupported dates, similar
percentages, signs, duplicate quotes and values absent from the actual evidence.
See [methodology and locally reproduced results](benchmarks/README.md).

## Limitations / safety

- Literal matches do not prove that the quote entails the claim, and numbers
  can refer to a different population, time window, or variable. A test explicitly
  shows this limitation. Human or semantic review is required.
- A missing exact quote may be a paraphrase, spelling/layout variation or OCR
  error, not a hallucination. We avoid fuzzy automatic acceptance.
- Normalization uses NFC, full-width ASCII mapping, whitespace collapsing,
  and removes spaces between CJK characters. Offsets are in normalized text
  rather than PDF coordinates. The tool preserves punctuation and number signs.
- Scanned documents require external OCR. PDFs with columns, tables, unusual
  fonts and equations can extract incorrectly. Blank pages are reported.
- The numeric parser supports a deliberate unit vocabulary, decimal values and
  selected currency prefixes. It rejects ambiguous/unsupported formats and does
  not infer unit conversions or validate arithmetic. Some unsupported units
  need a manual check; the parser is not a comprehensive measurement parser.
- Reports may contain sensitive quotes and claim text. Reviewing or sharing them
  is the user's decision. HTML is escaped and has no external assets or scripts.
  Only upload documents you are authorized to share.
- This is an early prototype. There are no independently measured adoption or
  accuracy claims. Test on authorized real documents and report failures.

Related work includes [ALCE](https://github.com/princeton-nlp/ALCE) for citation
evaluation and [Ethos](https://github.com/docushell/ethos) for deterministic
document evidence. This project focuses on simple source-agnostic evidence
contracts, bilingual numeric regression cases, and readable audit artifacts.

Try the [provider-neutral RAG integration example](examples/rag_integration.py) to route failed lexical evidence checks to human review.

MIT license. Contributions are welcome; see [CONTRIBUTING.md](CONTRIBUTING.md).
