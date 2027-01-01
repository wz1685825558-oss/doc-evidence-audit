# Roadmap

**Current:** an early local lexical evidence engine, JSON contract and escaped
HTML/JSON report with synthetic bilingual evaluation.

Priorities, based on real feedback rather than feature count:
1. Collect consented or public-domain real PDF examples and manually annotate
   quotes, numbers and invalid references, independent from engine development.
2. Publish a separate held-out evaluation set and record versions of parsers.
3. Add local OCR adapter with original document hashes, page positions and
   confidence warnings. Do not auto-accept fuzzy OCR matches.
4. Add optional semantic entailment as a separate evidence signal, evaluated
   against manually labelled examples; never conflate it with literal checks.
5. Evaluate integrations with RAG/agent frameworks and document a minimal
   reproducible CI use case.

No commitment is made to support a platform or dependency before it is tested.
