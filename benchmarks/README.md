# Synthetic bilingual development benchmark

Fixtures are wholly fictional and authored for this repository. They contain
pages in English and Chinese, including a blank page, duplicate quote, similar
percentages, positive/negative values, Chinese units, magnitude and currency
confusion, malformed number groups and deliberately unsupported identifiers/dates.

- `build_fixture.py` generates the page JSON, claim inputs, and manually
  assigned expected outputs without calling a model.
- `claims.json` contains the input claims; `expected.json` contains expected
  citation status and lexical pass/review decision.
- `run.py` compares the engine to the labels and a deliberately naive
  page-existence baseline. The baseline accepts any existing page, even when
  the page is blank or the claim is unsupported.

```
python benchmarks/build_fixture.py
python benchmarks/run.py
```

The labels reflect this project's defined lexical verification task. They do
not encode entailment, relevance, or general factual truth. Development data
was used to improve the engine and is not an unbiased held-out test. A naive
baseline that only checks page existence is intentionally weak, not state of
the art. This benchmark demonstrates functional behavior and reproducibility,
not that the engine outperforms other published systems.

See the separate real generated Chinese PDF example and unit suite for parser
and CLI integration. A future independent test set should be added before
claims about real-world accuracy.
