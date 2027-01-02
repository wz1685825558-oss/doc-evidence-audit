# Changelog

## 0.3.1 — 2027-01-02

- Accept raw JSON or one complete Markdown JSON block copied from an AI chat;
  reject surrounding commentary, multiple blocks, duplicate keys and nonstandard JSON constants.
- Add a reproducible, maintainer-authored handoff pilot using a 52-page public NASA PDF.
  Document a correct numeric claim that still requires review because its unit spelling is unsupported.
- Add three automated parser/CLI tests and direct bilingual demo feedback links.

## 0.3.0 — 2027-01-01

- Add interactive, self-contained browser replay of six actual engine outcomes,
  bilingual interface and downloadable evidence inputs.
- Publish a manually labelled 24-case post-development evaluation across three
  real public PDFs, using exact file hashes; document the before/after scores.
- Fix silently dropped numeric abbreviation `ft` and extend the conservative
  unit vocabulary; retain original gold labels and add regression coverage.
- Add a provider-neutral RAG evidence gate example and explicit limitations.

## 0.2.0 — 2027-01-01

- Initial local evidence auditor, physical-page matching, numeric checks,
  HTML/JSON reports, schema, 68 labelled synthetic bilingual cases, and CI.
