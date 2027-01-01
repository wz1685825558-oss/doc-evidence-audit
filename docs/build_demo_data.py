"""Replay actual local engine results in the public browser demo."""
from pathlib import Path
import json
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from doc_evidence.engine import audit
from doc_evidence.loaders import load_document
doc=load_document("demo",ROOT/"examples/chinese-demo.pdf")
payload=json.loads((ROOT/"examples/claims.json").read_text(encoding="utf-8"))
payload["claims"].extend([
    {"id":"invented-quote","statement":"合格率为100%。","citations":[{"document":"demo","page":1,"quote":"虚构研究：合格率为100%，预算为12.5万元。","numbers":["100%"]}]},
    {"id":"truncated-value","statement":"合格率为85%。","citations":[{"document":"demo","page":1,"quote":"虚构研究：合格率为85","numbers":["85%"]}]},
])
labels={
    "correct-rate":("Correct evidence","正确引用","The quoted text and numeric literal occur on page 1.","原文、页码、数字都匹配。"),
    "wrong-page":("Wrong page","错误页码","The quote exists, but on page 1 instead of page 2.","引文真实存在，但引用到了错误页面。"),
    "wrong-unit":("Wrong unit","单位错误","The source says 万元 (ten thousand yuan), not 元.","数字一样但单位差了一万倍。"),
    "omitted-number-check":("Hidden numeric mismatch","正文数字不匹配","The claim changes 85.5% to 95.5% without listing a numeric assertion.","即使没有单独列出数字，正文的错误数值也需复核。"),
    "invented-quote":("Invented quotation","虚构引句","The quoted string does not occur on either page.","原文没有这段引文。"),
    "truncated-value":("Truncated number","截断数字","A quote cuts through a number rather than citing the whole token.","引文截断了数值，不应按字面前缀放行。"),
}
result=audit(payload,{"demo":doc})
cases=[]
for c,r in zip(payload["claims"],result["claims"]):
    en,zh,desc_en,desc_zh=labels[c["id"]]
    cases.append({"id":c["id"],"label":{"en":en,"zh":zh},"description":{"en":desc_en,"zh":desc_zh},"input":c,"result":r})
data={"schema":"doc-evidence-demo/1","pages":list(doc.pages),"sha256":doc.sha256,"cases":cases,
      "benchmark_cases":68,"tests":18,"version":"0.3.0"}
# The data is written to a .js file so the demo also works from file://.
# No network calls and no dynamic execution of input.
(ROOT/"docs/demo-data.js").write_text("window.DOC_DEMO = "+json.dumps(data,ensure_ascii=False).replace("<","\\u003c")+";\n",encoding="utf-8",newline="\n")
print("Generated",len(cases),"actual engine cases")
