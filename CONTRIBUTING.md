# Contributing

Open an issue with the command, Python version, expected result, actual result,
and a minimal reproduction. Please use synthetic PDFs or share only documents
you have permission to redistribute. Never include private chats, credentials,
or student records.

Contributions that improve the project's usefulness:
- Additional independently labelled bilingual test cases, especially documents
  with complex formatting, OCR errors, numerals and units.
- False-pass and false-review reports including a source snippet and physical
  page number; do not silently relax the checker to accept paraphrases.
- Parser adapters that preserve source provenance and page positions.
- Developer integrations that respect local processing and disclose limitations.

Run both the unit tests and benchmark before submitting changes:

    python -m unittest discover -s tests -v
    python benchmarks/run.py

Do not fabricate user statistics or external benchmarks. We report development
fixtures separately from independently collected validation.
