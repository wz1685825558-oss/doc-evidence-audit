from __future__ import annotations
import argparse
import json
import sys
from pathlib import Path
from . import __version__
from .engine import audit
from .claims_io import parse_claims_text
from .loaders import load_sources
from .report import render_html

def main(argv: list[str]|None=None) -> int:
    p=argparse.ArgumentParser(prog="doc-evidence",description="Audits literal quotations and numeric evidence on physical PDF pages.")
    p.add_argument("--version",action="version",version=__version__)
    sub=p.add_subparsers(dest="command",required=True)
    a=sub.add_parser("audit",help="Audit a structured claim set against local documents.")
    a.add_argument("claims",help="UTF-8 JSON object or one standalone Markdown JSON code block.")
    a.add_argument("--source","-s",action="append",required=True,metavar="ID=PATH")
    a.add_argument("--output","-o",help="New JSON or HTML report path; defaults to stdout.")
    a.add_argument("--format",choices=["json","html"],default="json")
    a.add_argument("--min-quote-chars",type=int,default=8)
    args=p.parse_args(argv)
    try:
        payload=parse_claims_text(Path(args.claims).read_text(encoding="utf-8"))
        docs=load_sources(args.source)
        report=audit(payload,docs,args.min_quote_chars)
        output=render_html(report) if args.format=="html" else json.dumps(report,ensure_ascii=False,indent=2)+"\n"
        if args.output:
            with Path(args.output).open("x",encoding="utf-8",newline="\n") as f:
                f.write(output)
        else:
            print(output,end="")
        return 2 if report["summary"]["review_required"] or report["summary"]["unverified_declared"] else 0
    except (OSError,ValueError,TypeError,KeyError) as exc:
        print(f"Error: {exc}",file=sys.stderr)
        return 1
    except Exception as exc:
        print(f"Error ({type(exc).__name__}): {exc}",file=sys.stderr)
        return 1
