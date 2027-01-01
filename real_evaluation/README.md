# Real public-PDF post-development evaluation

Three publisher-provided documents:
- NIST SP 365, Metric Conversion Card (2024).
- NASA/JPL, Mars 2020 landing press kit (2021, historical).
- CFPB, Your Money, Your Goals toolkit, Chinese translation (historical).

See `sources.json` for precise publisher URLs, document titles, retrieval date
and SHA-256 checksums. The original PDFs are NOT redistributed. Only small
factual textual excerpts appear in the annotation file; no logos, images,
personal data or third-party photographs are included. These document excerpts
do not imply agency endorsement. For NIST, republished excerpts courtesy of the
National Institute of Standards and Technology. For NASA, source credited to
NASA/JPL. For CFPB, excerpts are from a historical source, not financial advice.

## Method

1. Download the exact versions from the provided URLs. Store them locally under
   the filenames in `sources.json` (do not add the PDFs to this repository).
2. Inspect physical PDF pages and freeze manually authored positive and
   contrastive negative cases before scoring. The labels cover real text,
   wrong physical pages, altered quotes, missing units and blank pages. A
   correct semantic claim that the strict lexical contract cannot verify is
   intentionally labelled "review needed", not factually false.
3. Run:

   ```sh
   python real_evaluation/annotate.py
   python real_evaluation/run.py --pdf-dir /path/to/pdfs
   ```

   The annotation script deterministically regenerates the 24 fixed examples;
   the evaluator verifies source hashes and does not fetch anything.

## Results

| Version | Matching manually assigned triage decisions | Notes |
|---|---:|---|
| 0.2.0 (before fixing this set) | 23/24 | Case nist-06 exposed that an unsupported abbreviation could be silently stripped from a numeric statement. |
| 0.3.0 (after targeted correction) | 24/24 | Expanded explicit unit vocabulary; kept the original labels and added a regression test. |

Both machine-readable outputs are included. The second score is a **post-fix
regression result**, not a held-out estimate. The first evaluation was authored
by the project after initial engine development, not by a third-party evaluator.
Neither score measures semantic truth, broad accuracy, real usage or superiority
to other tools. Future work should evaluate a separate independently labelled
document collection. A table row's unit can be expressed in a separate column or
spelled-out word; lexical checks intentionally flag unsupported layouts.
