"""Optional generated long-document smoke test; no hardware claims."""
import json
from time import perf_counter
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from doc_evidence.engine import Document,audit

def main():
    count=600
    pages=tuple(f"Physical page {i+1}. This synthetic measurement is {i+1000} mg. " + ("Non-evidence filler. "*250) for i in range(count))
    doc=Document("long","synthetic", "not-a-file",pages)
    claims={"schema":"doc-evidence-claims/1","claims":[
        {"id":f"case-{i}","statement":f"The measurement is {i+1000} mg.",
         "citations":[{"document":"long","page":i+1,"quote":f"This synthetic measurement is {i+1000} mg."}]}
        for i in range(0,count,3)]}
    t=perf_counter()
    result=audit(claims,{"long":doc})
    elapsed=perf_counter()-t
    print(json.dumps({"pages":count,"claims":len(claims["claims"]),"passed":result["summary"]["evidence_checks_pass"],
                      "seconds":round(elapsed,3),"note":"Generated smoke test; timings are environment dependent."},indent=2))
    return int(result["summary"]["review_required"]!=0)

if __name__=="__main__":
    raise SystemExit(main())
