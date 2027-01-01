"""Render a self-contained, escaped report; never run document/AI HTML."""
from html import escape

def e(value) -> str:
    return escape(str(value),quote=True)

def render_html(report: dict) -> str:
    rows=[]
    for c in report["claims"]:
        checks=[]
        for x in c["citations"]:
            numbers="".join(f"<li>{e(n['literal'])}: <b>{e(n['status'])}</b></li>" for n in x["numeric_checks"])
            other=x.get("other_matching_pages",[])
            msg=f"<p>Other matching pages: {e(', '.join(map(str,other)))}</p>" if other else ""
            checks.append(f"<div class='citation'><h3>{e(x['document'])} · physical page {e(x['page'])} <span class='tag'>{e(x['status'])}</span></h3>"
                          f"<blockquote>{e(x['quote'])}</blockquote>{msg}<ul>{numbers}</ul></div>")
        automatic="".join(f"<li>{e(n['literal'])}: <b>{e(n['status'])}</b></li>" for n in c.get("statement_numeric_checks",[]))
        statement_numbers=f"<p><b>Statement numeric check</b></p><ul>{automatic}</ul>" if automatic else ""
        status=c["status"]
        cl="pass" if status=="evidence_checks_pass" else "review"
        rows.append(f"<article class='{cl}'><div class='head'><b>{e(c['id'])}</b><span>{e(status)}</span></div>"
                    f"<p class='statement'>{e(c['statement'])}</p>{statement_numbers}{''.join(checks)}</article>")
    s=report["summary"]
    unverified=report.get("unverified_declared",[])
    omitted=("<h2>Unverified claims declared by the source AI</h2><ul>"+
             "".join(f"<li>{e(x)}</li>" for x in unverified)+"</ul>") if unverified else ""
    docs="".join(f"<li><b>{e(d['id'])}</b> · {e(d['name'])} · {d['page_count']} pages · "
                 f"<code>{e(d['sha256'])}</code></li>" for d in report["documents"])
    return f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<title>Document Evidence Audit</title>
<style>
:root{{color-scheme:light;--text:#132525;--muted:#526866;--bg:#f4f7f5;--border:#dce5e0;--green:#137959;--amber:#9c5906}}
*{{box-sizing:border-box}}body{{font-family:system-ui,sans-serif;color:var(--text);background:var(--bg);margin:0}}
main{{max-width:1050px;margin:auto;padding:40px 22px}}header{{border-bottom:1px solid var(--border);padding-bottom:18px}}
h1{{margin:7px 0 12px;font-size:clamp(26px,4vw,42px);letter-spacing:-.04em}}p{{line-height:1.6}}.eyebrow{{font-size:12px;text-transform:uppercase;letter-spacing:.14em;color:var(--green);font-weight:bold}}
.cards{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin:22px 0}}.card{{background:white;padding:18px;border:1px solid var(--border);border-radius:12px}}.card strong{{display:block;font-size:32px}}.card small{{color:var(--muted)}}.card:nth-child(2) strong{{color:var(--green)}}.card:nth-child(3) strong{{color:var(--amber)}}article{{background:#fff;border:1px solid var(--border);border-left:5px solid var(--green);border-radius:10px;padding:18px;margin:12px 0}}article.review{{border-left-color:var(--amber)}}.head{{display:flex;justify-content:space-between;gap:10px;align-items:center}}.head span,.tag{{font-size:12px;padding:4px 8px;border-radius:6px;background:#eaf0ed;color:var(--muted);overflow-wrap:anywhere}}.statement{{font-size:17px}}.citation{{border-top:1px solid var(--border);padding-top:8px}}h3{{font-size:14px}}blockquote{{margin:8px 0;padding:10px 13px;background:#f4f7f5;border-radius:6px;white-space:pre-wrap;overflow-wrap:anywhere}}ul{{padding-left:22px}}li{{line-height:1.6;overflow-wrap:anywhere}}code{{font-size:11px}}.notice{{background:#fff7e7;border:1px solid #ecd8ae;padding:12px 16px;border-radius:10px;color:#70460b}}@media(max-width:560px){{main{{padding:20px 14px}}.cards{{gap:6px}}.card{{padding:10px}}.card strong{{font-size:25px}}.head{{align-items:start;flex-direction:column}}}}
</style><main><header><div class="eyebrow">Local · deterministic · evidence audit</div><h1>Document Evidence Audit</h1>
<p>Physical page and quotation checks. No model or network request.</p></header>
<div class="cards"><div class="card"><strong>{s['claims']}</strong><small>Claims</small></div><div class="card"><strong>{s['evidence_checks_pass']}</strong><small>Evidence checks pass</small></div><div class="card"><strong>{s['review_required']}</strong><small>Need review</small></div></div>
<p class="notice"><b>Not a truth verdict.</b> A literal quote and matching number can still be irrelevant, misinterpreted, or missing qualifiers. Human or semantic review is still required.</p>
<h2>Source inventory</h2><ul>{docs}</ul>{omitted}<h2>Claim evidence</h2>{''.join(rows)}</main></html>"""
