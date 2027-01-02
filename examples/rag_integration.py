"""Minimal model-agnostic adapter for a RAG/agent evidence gate.

Run from the repository root after pip installing the package.
The example uses the bundled fictional document and claims, makes no model/API
calls, and outputs explicit lexical review signals for integration.
"""
from pathlib import Path
import json
from doc_evidence.engine import audit
from doc_evidence.claims_io import parse_claims_text
from doc_evidence.loaders import load_document

def review_model_output(model_json: str, sources: dict, *, require_manual: bool=False) -> dict:
    """Return an evidence report; invalid model JSON/schema raises ValueError."""
    parsed=parse_claims_text(model_json)
    report=audit(parsed,sources)
    # Never convert a lexical pass into authorization for an irreversible action.
    review=bool(report["summary"]["review_required"] or report["summary"]["unverified_declared"] or require_manual)
    return {"routing":"human_review" if review else "lexical_checks_passed",
            "disclaimer":"A literal evidence match does not prove entailment or factual truth.",
            "report":report}

if __name__=="__main__":
    root=Path(__file__).resolve().parent
    document=load_document("demo",root/"chinese-demo.pdf")
    raw=(root/"claims.json").read_text(encoding="utf-8")
    print(json.dumps(review_model_output(raw,{"demo":document}),ensure_ascii=False,indent=2))
