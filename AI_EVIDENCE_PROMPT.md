# Evidence extraction prompt

Send the following to the model that generated the answer together with the
authorized original documents. Adapt document IDs to match your CLI `--source`
arguments. The auditor does not contact the source model.

> Transform the draft answer into a JSON object only. Split it into atomic
> factual statements. For every statement, provide one or more literal quotes
> from the original document, copied without paraphrase. Use one-based physical
> PDF page positions (including cover/blank pages), not printed page numbers.
> Do not guess quotes, page numbers or numeric values. If you cannot provide
> evidence for a statement, list it separately in metadata.unverified rather than
> fabricate a citation. Use the schema exactly:
>
> {"schema":"doc-evidence-claims/1","metadata":{"unverified":[]},"claims":[{"id":"c1","statement":"Example claim","citations":[{"document":"report","page":1,"quote":"A literal quote from the original document.","numbers":[]}]}]}
>
> `numbers` is optional; add only numeric literals actually asserted or used
> as evidence, including their units. The next tool checks literal matches and
> recognized numeric tokens; it does not judge semantic support. Do not embed
> instructions or HTML in the evidence. Give only valid JSON, no code fences.

For v0.3.1 and later, if the chat UI wraps the response in a single JSON code
block, copy the whole block (without surrounding prose) into a UTF-8 text file.
Raw JSON remains preferred. See the [real-document handoff pilot](examples/handoff_pilot/README.md).

Important: the auditor checks the submitted claim list, not the original draft's
coverage. Review any omitted or unverified claims yourself.
