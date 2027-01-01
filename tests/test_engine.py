import unittest
from decimal import Decimal
from doc_evidence.engine import Document,audit,normalize,numeric_keys,parse_literal,verify_citation

def doc(pages,id="demo"):
    return Document(id,id+".pdf","fake-sha",tuple(pages))

def payload(statement,citations):
    return {"schema":"doc-evidence-claims/1","claims":[{"id":"c","statement":statement,"citations":citations}]}

def citation(quote,page=1,numbers=None,id="demo"):
    return {"document":id,"page":page,"quote":quote,"numbers":numbers or []}

class EngineTests(unittest.TestCase):
    def test_unicode_width_only_not_superscripts(self):
        self.assertEqual(normalize("合 格\n率８５．５％"),"合格率85.5%")
        self.assertEqual(normalize("measurement m²"),"measurement m²")

    def test_quotes_and_wrong_pages(self):
        docs={"demo":doc(["Sample response rate was 25%.","Sample response rate was 12%.",""])}
        self.assertEqual(verify_citation(citation("Sample response rate was 25%."),docs)["status"],"quote_matched")
        r=verify_citation(citation("Sample response rate was 25%.",2),docs)
        self.assertEqual((r["status"],r["other_matching_pages"]),("wrong_page",[1]))
        self.assertEqual(verify_citation(citation("Sample response rate was 25%.",3),docs)["status"],"unreadable_page")
        self.assertEqual(verify_citation(citation("Sample response rate was 25%.",4),docs)["status"],"page_out_of_range")

    def test_not_a_partial_number_or_unit(self):
        docs={"demo":doc(["Reported response rate was 120%. Total volume was 12 mg."])}
        for q in ("Reported response rate was 12","Reported response rate was 120","Total volume was 12"):
            self.assertEqual(verify_citation(citation(q),docs)["status"],"quote_truncates_token")

    def test_numbers_only_in_literal_quote_not_whole_page(self):
        docs={"demo":doc(["Sample response rate was 25%. There were 120 participants."])}
        r=audit(payload("There were 120 participants.",[citation("Sample response rate was 25%.")]),docs)
        self.assertEqual(r["summary"]["review_required"],1)
        self.assertEqual(r["claims"][0]["statement_numeric_checks"][0]["status"],"not_in_matched_quotes")

    def test_exact_large_decimals(self):
        value="123456789012345678901234567890.12"
        self.assertEqual(parse_literal(value),(Decimal(value),""))
        docs={"demo":doc([f"Exact account value was {value}."])}
        r=audit(payload(f"Exact account value was {value}.",[citation(f"Exact account value was {value}.")]),docs)
        self.assertEqual(r["summary"]["review_required"],0)

    def test_numeric_parser_rejects_partial_or_unknown_literals(self):
        for bad in ("2027-01-01","12,34","12.3.4","1e3","20 GBps","around 20 mg","20 apples","1-2","--5","AB120",""):
            with self.subTest(bad=bad):
                self.assertIsNone(parse_literal(bad))
        for bad in ("2027-01-01","12,34","12.3.4","1e3","20 GBps","1-2","--5","AB120"):
            self.assertEqual(numeric_keys(bad),[])
        self.assertEqual(parse_literal("USD 1,200"),(Decimal("1200"),"USD"))

    def test_magnitude_and_percent_units(self):
        self.assertEqual(parse_literal("20 percent"),parse_literal("20%"))
        self.assertNotEqual(parse_literal("3 percentage points"),parse_literal("3%"))
        self.assertNotEqual(parse_literal("5 million"),parse_literal("5"))
        docs={"demo":doc(["The amount is 5 million. The change is 3 percentage points."])}
        self.assertEqual(audit(payload("The amount is 5.",[citation("The amount is 5 million.")]),docs)["summary"]["review_required"],1)

    def test_abbreviated_unit_not_erased(self):
        # Post-development public NIST conversion-card case: the old lexer
        # silently stripped "ft" in a statement to a unitless number.
        self.assertEqual(parse_literal("3.28 ft"),(Decimal("3.28"),"ft"))
        docs={"demo":doc(["m meter 3.28 foot ft"])}
        r=audit(payload("The listed factor is 3.28 ft.",[citation("m meter 3.28 foot ft")]),docs)
        self.assertEqual(r["summary"]["review_required"],1)

    def test_statement_numbers_auto(self):
        docs={"demo":doc(["Sample response rate was 25%."])}
        for statement,pass_ in [("Rate is 25%.",True),("Rate is 25.0%.",True),("Rate is 25.",False),("Rate is 35%.",False)]:
            with self.subTest(statement=statement):
                r=audit(payload(statement,[citation("Sample response rate was 25%.")]),docs)
                self.assertEqual(bool(r["summary"]["evidence_checks_pass"]),pass_)

    def test_multi_document_match(self):
        docs={"demo":doc(["The sample size was 120 participants."]),"other":doc(["The response rate was 25%."],"other")}
        r=audit(payload("120 participants; rate 25%.",[citation("The sample size was 120 participants."),citation("The response rate was 25%.",id="other")]),docs)
        self.assertEqual(r["summary"]["review_required"],0)
        self.assertEqual(r["claims"][0]["statement_numeric_checks"][1]["locations"],[{"document":"other","page":1}])

    def test_duplicate_quote_warning(self):
        docs={"demo":doc(["All measurements are preliminary. All measurements are preliminary.","All measurements are preliminary."])}
        r=verify_citation(citation("All measurements are preliminary."),docs)
        self.assertEqual(r["occurrences"],2)
        self.assertEqual(r["other_matching_pages"],[2])

    def test_bad_schemas_fail_closed(self):
        docs={"demo":doc(["Sample response rate was 25%."])}
        cases=[{},{"schema":"doc-evidence-claims/1","claims":[]},payload("x",[{"document":"demo","page":True,"quote":"a literal quote"}]),payload("x",[{"document":"demo","page":1,"quote":"a literal quote","number":["25%"]}])]
        for bad in cases:
            with self.subTest(bad=bad),self.assertRaises(ValueError):
                audit(bad,docs)

    def test_exact_quote_still_does_not_entail_statement(self):
        # Deliberate limitation test: a correct quote can contradict the claim.
        docs={"demo":doc(["The intervention did not improve outcomes."])}
        r=audit(payload("The intervention improved outcomes.",[citation("The intervention did not improve outcomes.")]),docs)
        self.assertEqual(r["summary"]["evidence_checks_pass"],1)
        self.assertIn("not semantic entailment",r["scope"])
