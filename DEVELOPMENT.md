# Development review: initial 0.2.0 prototype

The implementation evolved through concrete tests and corrections, not
artificial release/commit churn.

1. **Literal evidence:** page-specific quote checks, alternate-page discovery,
   document hashes and normalized offsets. Repeated citations and blank pages
   are explicitly represented.
2. **Numeric adversarial checks:** exploratory tests exposed partial parses of
   malformed values (`12,34`), dates (`2027-01-01`), and incompatible unit
   suffixes (`20 GBps`). Numeric token boundaries, strict literal parsing
   and full span checks were introduced. A quote ending at `12` within
   `120%` now requires review.
3. **Unlisted numeric claims:** a correct quote previously could pass even if
   the AI supplied an unsupported number in its statement but omitted it
   from the optional numeric list. The verifier now automatically checks
   recognized statement numbers against all matched evidence spans. It
   treats unsupported digit fragments conservatively. Declared unverified
   statements remain visible as review-required.
4. **Bilingual and report checks:** generated a real two-page Chinese PDF and
   tested extraction with pypdf. Preserved exact large Decimal values, chose
   explicit percent/percentage-point aliases without inferring unit
   conversions, and escaped all untrusted HTML report fields.
5. **Reproduction:** the synthetic development benchmark has 68 cases and
   the unit/integration suite 17 tests. A separate generated 600-page,
   200-claim smoke test exercises scale. See machine-readable benchmark
   results for this run. These are regression checks on development data,
   not external adoption, independent accuracy or semantic fact verification.

The next milestone should be an independent real-document evaluation
and user trial. Review all real documents for privacy and redistribution
rights before publishing fixtures.
