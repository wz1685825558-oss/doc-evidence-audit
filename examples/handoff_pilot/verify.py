"""Check the frozen pilot labels and original document fingerprint."""
from pathlib import Path
import argparse
import json

EXPECTED_SHA = "a7b6898ee1df1af202d91ee9ecb57c3866fc95760521e0edf9a9b6acd41db054"

def main():
    p = argparse.ArgumentParser()
    p.add_argument("report", type=Path)
    a = p.parse_args()
    payload = json.loads(a.report.read_text(encoding="utf-8"))
    expected = json.loads(Path(__file__).with_name("expected.json").read_text(encoding="utf-8"))
    results = payload["claims"]
    actual = {c["id"]: c["status"] for c in results}
    documents = payload["documents"]
    if (payload.get("schema") != "doc-evidence-report/1"
            or len(documents) != 1 or documents[0]["id"] != "webb"
            or documents[0]["page_count"] != 52
            or documents[0]["sha256"] != EXPECTED_SHA):
        p.exit(1, "Report/PDF fingerprint does not match this pilot.\n")
    if actual != expected or len(results) != len(expected):
        p.exit(1, f"Verdict mismatch: {actual!r}\n")
    print(f"{len(expected)}/{len(expected)} frozen pilot verdicts matched.")

if __name__ == "__main__":
    main()
