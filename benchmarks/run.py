"""Compare literal evidence audit with a naive page-existence baseline."""
from pathlib import Path
import json
import sys

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
from doc_evidence.engine import audit
from doc_evidence.loaders import load_document

def load(name):
    return json.loads((ROOT/name).read_text(encoding="utf-8"))

def main():
    expected=load("expected.json"); payload=load("claims.json")
    docs={key:load_document(key,ROOT/f"{key}_pages.json") for key in ("en","zh")}
    report=audit(payload,docs)
    gold=set(expected)
    if gold!={c["id"] for c in report["claims"]}:
        raise SystemExit("Fixture labels and claim IDs differ.")
    errors=[]
    baseline_errors=0
    for c in report["claims"]:
        x=c["citations"][0]
        y=expected[c["id"]]
        predicted=c["status"]=="evidence_checks_pass"
        baseline=x["document"] in docs and 1<=x["page"]<=len(docs[x["document"]].pages)
        baseline_errors+=baseline!=y["pass"]
        if predicted!=y["pass"] or x["status"]!=y["citation_status"]:
            errors.append({"id":c["id"],"expected":y,"actual_status":x["status"],"actual_pass":predicted})
    summary={"cases":len(gold),"exact_label_pass":len(gold)-len(errors),
             "label_mismatches":errors,"page_only_baseline_accuracy":(len(gold)-baseline_errors)/len(gold),
             "note":"Synthetic development benchmark; not independent validation or semantic fact checking."}
    print(json.dumps(summary,ensure_ascii=False,indent=2))
    return 1 if errors else 0

if __name__=="__main__":
    raise SystemExit(main())
