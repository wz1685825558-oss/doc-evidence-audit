"""Score frozen manual labels against exact public PDF copies; no network in audit."""
from pathlib import Path
import argparse,hashlib,json,sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
from doc_evidence.engine import audit
from doc_evidence.loaders import load_document

def read(name):
    return json.loads((ROOT/name).read_text(encoding="utf-8"))

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--pdf-dir",required=True,help="Directory containing nist.pdf, mars.pdf, cfpb-zh.pdf")
    args=parser.parse_args()
    manifest=read("sources.json")
    docs={}
    for entry in manifest["sources"]:
        path=Path(args.pdf_dir)/entry["file"]
        digest=hashlib.sha256(path.read_bytes()).hexdigest()
        if digest!=entry["sha256"]:
            raise SystemExit(f"Source version mismatch: {entry['file']}; use the documented revision.")
        docs[entry["id"]]=load_document(entry["id"],path)
    labels=read("labels.json")
    r=audit(read("claims.json"),docs)
    items=[]
    for c in r["claims"]:
        x=labels[c["id"]]
        e=c["citations"][0]
        passed=c["status"]=="evidence_checks_pass"
        items.append({"id":c["id"],"expected_pass":x["expected_pass"],"actual_pass":passed,"status":e["status"],
                      "actual_statement_numbers":c["statement_numeric_checks"],"reason":x["reason"]})
    mismatches=[x for x in items if x["expected_pass"]!=x["actual_pass"]]
    result={"cases":len(items),"matching_triage":len(items)-len(mismatches),
            "mismatches":mismatches,"items":items,
            "scope":"Maintainer-authored manual post-development public-PDF lexical checks; not independent fact accuracy or a user-adoption metric."}
    print(json.dumps(result,ensure_ascii=False,indent=2))
    return bool(mismatches)
if __name__=="__main__":
    raise SystemExit(main())
