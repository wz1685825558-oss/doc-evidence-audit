from pathlib import Path
import json
import os
import subprocess
import sys
import tempfile
import unittest
from doc_evidence.loaders import load_document
from doc_evidence.report import render_html

ROOT=Path(__file__).resolve().parents[1]

def cli(*args):
    return subprocess.run([sys.executable,"-m","doc_evidence",*map(str,args)],cwd=ROOT,
                          capture_output=True,text=True,encoding="utf-8",
                          env={**os.environ,"PYTHONUTF8":"1"})

class CLITests(unittest.TestCase):
    def test_actual_chinese_pdf(self):
        doc=load_document("demo",ROOT/"examples/chinese-demo.pdf")
        self.assertEqual(len(doc.pages),2)
        self.assertIn("合格率为85.5%",doc.pages[0])
        self.assertIn("合格率为80%",doc.pages[1])

    def test_example_run_json_html_and_exit(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)
            args=["audit",ROOT/"examples/claims.json","--source",f"demo={ROOT/'examples/chinese-demo.pdf'}"]
            r=cli(*args,"-o",p/"report.json")
            self.assertEqual(r.returncode,2,r.stderr)
            report=json.loads((p/"report.json").read_text(encoding="utf-8"))
            self.assertEqual((report["summary"]["evidence_checks_pass"],report["summary"]["review_required"]),(1,3))
            r=cli(*args,"--format","html","-o",p/"report.html")
            self.assertEqual(r.returncode,2,r.stderr)
            self.assertIn("Not a truth verdict",(p/"report.html").read_text(encoding="utf-8"))
            self.assertEqual(cli(*args,"-o",p/"report.json").returncode,1)

    def test_good_claim_exit_zero_and_bad_input_exit_one(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)
            data=json.loads((ROOT/"examples/claims.json").read_text(encoding="utf-8"))
            data["claims"]=data["claims"][:1]
            claims=p/"good.json"
            claims.write_text(json.dumps(data,ensure_ascii=False),encoding="utf-8")
            result=cli("audit",claims,"--source",f"demo={ROOT/'examples/chinese-demo.pdf'}")
            self.assertEqual(result.returncode,0,result.stderr)
            data["metadata"]={"unverified":["An uncited separate assertion."]}
            claims.write_text(json.dumps(data,ensure_ascii=False),encoding="utf-8")
            result=cli("audit",claims,"--source",f"demo={ROOT/'examples/chinese-demo.pdf'}")
            self.assertEqual(result.returncode,2,result.stderr)
            self.assertEqual(json.loads(result.stdout)["summary"]["unverified_declared"],1)
            claims.write_text("{}",encoding="utf-8")
            self.assertEqual(cli("audit",claims,"--source",f"demo={ROOT/'examples/chinese-demo.pdf'}").returncode,1)

    def test_single_fenced_chat_output_support_and_fail_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)
            raw=(ROOT/"examples/claims.json").read_text(encoding="utf-8")
            claims=p/"chat-output.md"
            claims.write_text("```json\n"+raw+"\n```\n",encoding="utf-8")
            args=["audit",claims,"--source",f"demo={ROOT/'examples/chinese-demo.pdf'}"]
            r=cli(*args)
            self.assertEqual(r.returncode,2,r.stderr)
            self.assertEqual(json.loads(r.stdout)["summary"]["claims"],4)
            claims.write_text("Here are the claims:\n```json\n"+raw+"\n```",encoding="utf-8")
            self.assertEqual(cli(*args).returncode,1)

    def test_html_escapes_untrusted_input(self):
        r={"summary":{"claims":1,"evidence_checks_pass":1,"review_required":0},
           "documents":[],"claims":[{"id":"x","statement":"<img src=x onerror=alert(1)>","status":"evidence_checks_pass",
           "citations":[{"document":"<script>","page":1,"quote":"<script>alert(1)</script>","status":"quote_matched","numeric_checks":[]}]}]}
        html=render_html(r)
        self.assertNotIn("<script>",html)
        self.assertNotIn("<img src=x",html)
        self.assertIn("&lt;script&gt;",html)
        self.assertIn("Content-Security-Policy",html)

    def test_pdf_and_json_hashes(self):
        import hashlib
        for path in (ROOT/"examples/chinese-demo.pdf",ROOT/"benchmarks/en_pages.json"):
            self.assertEqual(load_document("x",path).sha256,hashlib.sha256(path.read_bytes()).hexdigest())
