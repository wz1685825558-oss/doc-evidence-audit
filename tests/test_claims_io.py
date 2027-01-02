import json
import unittest
from doc_evidence.claims_io import parse_claims_text


class ClaimsIOTests(unittest.TestCase):
    def test_bare_and_fenced_are_identical(self):
        obj = {"schema": "doc-evidence-claims/1", "claims": [{"quote": "中文 ```"}]}
        raw = json.dumps(obj, ensure_ascii=False)
        for text in (raw, "\ufeff" + raw, "\n" + raw + "\n",
                     "```json\n" + raw + "\n```",
                     "```JSON\r\n" + raw + "\r\n```", "```\n" + raw + "\n```"):
            with self.subTest(text=text):
                self.assertEqual(parse_claims_text(text), obj)

    def test_rejects_extra_text_malformed_or_ambiguous_input(self):
        raw = '{"schema":"doc-evidence-claims/1","claims":[]}'
        for text in ("Explanation:\n" + raw, raw + "\nExtra",
                     "```json\n" + raw + "\n```\nUnverified claim",
                     "```json\n" + raw + "\n```\n```json\n" + raw + "\n```",
                     "````json\n" + raw + "\n````", "```json\n" + raw,
                     '{"claims":[],"claims":[1]}', '{"nested":{"x":1,"x":2}}',
                     '{"x":NaN}', '{"x":Infinity}', '[1]', 'null'):
            with self.subTest(text=text), self.assertRaises(ValueError):
                parse_claims_text(text)
