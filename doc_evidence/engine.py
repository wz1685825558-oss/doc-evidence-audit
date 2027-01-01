"""Conservative literal evidence checks on physical PDF pages or page JSON."""
from __future__ import annotations
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from collections import Counter
import re
import unicodedata

# Explicit units, case matters. Units are not converted, to avoid accidental
# equivalence between differently scaled or scoped values.
UNITS = ("个百分点","percentage points","per cent","percent","million","billion","thousand","千瓦时","人民币","万美元","百万","亿元","万元","万人",
         "MHz","GHz","kWh","GB","MB","KB","USD","CNY","JPY","RMB","km","cm","mm","kg","mg",
         "ft","yd","mi","lb","oz","gal","qt","ha","kPa","bar",
         "ms","mL","mAh","Wh","kW","MPa","Pa","mmHg","ppm","°C","°F","%","‰","元","万","亿",
         "年","月","日","天","小时","分钟","秒","人","件","次","名","条","个","项","例","台","所","米","吨","克","倍","分","W","V","A",
         "m","g","s","h","L")
UNIT_ALIASES = {"percent":"%","per cent":"%","percentage points":"百分点","个百分点":"百分点"}
UNIT_RE = "|".join(re.escape(u) for u in sorted(UNITS, key=len, reverse=True))
# Match whole decimal lexemes. Dates, scientific notation, malformed
# thousands separators and identifiers are not silently split into values.
NUMBER_RE = re.compile(
    r"(?<![\dA-Za-z_.+\-])(?<!\d,)(?P<num>[+\-]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?)(?![\d+\-]|[.,]\d|\.\.)"
)
SUFFIX_RE = re.compile(r" *(?P<unit>" + UNIT_RE + r")")
PREFIX_RE = re.compile(r"(?<![A-Za-z0-9])(?P<unit>USD|CNY|JPY|RMB|[$€£¥]) *$")
CJK = r"\u3400-\u9fff\uf900-\ufaff"
WIDTH = {ord(chr(n)): chr(n - 0xFEE0) for n in range(0xFF01, 0xFF5F)}
WIDTH.update({0x3000: " ", 0x00A0: " "})

def normalize(value: str) -> str:
    """NFC and fullwidth map; preserve case, punctuation and minus signs."""
    value = unicodedata.normalize("NFC", value).translate(WIDTH)
    value = re.sub(r"\s+", " ", value).strip()
    return re.sub(f"(?<=[{CJK}]) (?=[{CJK}])", "", value)

def quote_length(quote: str) -> int:
    return len(re.sub(r"\s", "", quote))

@dataclass(frozen=True)
class NumericToken:
    value: Decimal
    unit: str
    start: int
    end: int

def numeric_tokens(normalized: str) -> list[NumericToken]:
    """Find conservative complete supported value tokens in normalized text."""
    text = normalized.replace("−", "-")
    result = []
    for m in NUMBER_RE.finditer(text):
        start, end = m.span()
        # Disallow adjacent identifiers/exponents or a malformed dotted value.
        if end < len(text) and re.match(r"[A-Za-z_]", text[end]):
            # A supported suffix like mg is allowed if it is a whole unit.
            if not SUFFIX_RE.match(text, end):
                continue
        prefix_start=max(0,start-16)
        pref = PREFIX_RE.search(text[prefix_start:start])
        suffix = SUFFIX_RE.match(text, end)
        unit = ""
        if suffix:
            u = suffix["unit"]
            after = suffix.end()
            # Do not mistake GBps for GB, or USDfoo for USD. CJK units are
            # exact longest-match known units, with no conversion inference.
            if after < len(text) and u[-1].isascii() and u[-1].isalpha() and text[after].isascii() and text[after].isalnum():
                continue
            # 20GBps was rejected above; if a prefix and suffix exist the
            # currency scope is ambiguous, so don't certify this token.
            if pref:
                continue
            unit, end = u, after
        elif pref:
            unit, start = pref["unit"], prefix_start + pref.start()
        elif end < len(text) and re.match(r"[A-Za-z_]", text[end]):
            continue
        try:
            number = Decimal(m["num"].replace(",", ""))
        except InvalidOperation:
            continue
        result.append(NumericToken(number,UNIT_ALIASES.get(unit,unit),start,end))
    return result

def numeric_keys(value: str) -> list[tuple[Decimal, str]]:
    return [(t.value,t.unit) for t in numeric_tokens(normalize(value))]

def parse_literal(value: str) -> tuple[Decimal,str] | None:
    """A requested number must be exactly one complete supported literal."""
    text=normalize(value)
    tokens=numeric_tokens(text)
    if len(tokens)!=1 or tokens[0].start!=0 or tokens[0].end!=len(text):
        return None
    return tokens[0].value,tokens[0].unit

def quote_spans(quote: str, page: str) -> list[tuple[int,int]]:
    spans=[]
    cursor=0
    while (start:=page.find(quote,cursor))!=-1:
        end=start+len(quote)
        cursor=start+1
        spans.append((start,end))
    return spans

def safe_spans(quote: str,page: str) -> list[tuple[int,int]]:
    tokens=numeric_tokens(page)
    spans=[]
    for start,end in quote_spans(quote,page):
        # A substring cutting a numeric token (including units) is not a
        # full literal occurrence, even if the caller omits numeric checks.
        if any(t.start<start<t.end or t.start<end<t.end for t in tokens):
            continue
        # Prevent matching a fragment inside an ASCII identifier/word.
        # This deliberately does not force word boundaries in Chinese.
        if start>0 and re.fullmatch(r"[A-Za-z0-9_]",quote[0]) and re.fullmatch(r"[A-Za-z0-9_]",page[start-1]):
            continue
        if end<len(page) and re.fullmatch(r"[A-Za-z0-9_]",quote[-1]) and re.fullmatch(r"[A-Za-z0-9_]",page[end]):
            continue
        spans.append((start,end))
    return spans

@dataclass(frozen=True)
class Document:
    id: str
    name: str
    sha256: str
    pages: tuple[str, ...]

    @property
    def normalized(self) -> tuple[str,...]:
        return tuple(normalize(p) for p in self.pages)

def _result(document: str, page: int, quote: str, status: str, **extra) -> dict:
    return {"document": document, "page": page, "quote": quote, "status": status, **extra}

def verify_citation(citation: dict, documents: dict[str, Document], min_quote_chars: int = 8,
                    normalized_cache: dict[str, tuple[str,...]] | None = None) -> dict:
    """Check a quotation's page and requested literal values; no entailment."""
    doc_id = citation["document"]
    page = citation["page"]
    quote = citation["quote"]
    literals = citation.get("numbers", [])
    q = normalize(quote)
    doc = documents.get(doc_id)
    if doc is None:
        return _result(doc_id, page, quote, "unknown_document", numeric_checks=[])
    if not 1 <= page <= len(doc.pages):
        return _result(doc_id, page, quote, "page_out_of_range", total_pages=len(doc.pages), numeric_checks=[])
    if quote_length(q) < min_quote_chars:
        return _result(doc_id, page, quote, "quote_too_short", minimum_characters=min_quote_chars, numeric_checks=[])
    pages = normalized_cache[doc_id] if normalized_cache is not None else doc.normalized
    cited = pages[page - 1]
    raw_match_pages=[n for n,p in enumerate(pages,1) if q in p]
    by_page={n:safe_spans(q,pages[n-1]) for n in raw_match_pages}
    match_pages=[n for n,spans in by_page.items() if spans]
    if not cited:
        return _result(doc_id,page,quote,"unreadable_page",other_matching_pages=match_pages,numeric_checks=[])
    if page not in match_pages:
        status="wrong_page" if match_pages else ("quote_truncates_token" if raw_match_pages else "quote_not_found")
        return _result(doc_id,page,quote,status,other_matching_pages=match_pages,numeric_checks=[])
    tokens=numeric_tokens(cited)
    requested=[parse_literal(literal) for literal in literals]
    checks_by_span=[]
    for start,end in by_page[page]:
        available={(t.value,t.unit) for t in tokens if start<=t.start and t.end<=end}
        checks=[{"literal":literal,"status":"invalid_literal" if key is None else "present" if key in available else "not_in_quote"} for literal,key in zip(literals,requested)]
        checks_by_span.append((start,end,checks))
    # A numeric check must be supported by one actual occurrence. Pick the
    # best single span, rather than pooling over different occurrences.
    start,end,checks=max(checks_by_span,key=lambda item:sum(x["status"]=="present" for x in item[2]))
    values=[{"value":str(t.value),"unit":t.unit} for t in tokens if start<=t.start and t.end<=end]
    return _result(doc_id,page,quote,"quote_matched",
                   normalized_start=start,normalized_end=end,
                   other_matching_pages=[n for n in match_pages if n!=page],
                   occurrences=len(by_page[page]),numeric_checks=checks,evidence_numeric_values=values)

def validate_claims(payload: object) -> list[dict]:
    """Fail closed on bad schemas instead of silently skipping input."""
    if not isinstance(payload, dict) or payload.get("schema") != "doc-evidence-claims/1":
        raise ValueError("Expected object with schema 'doc-evidence-claims/1'.")
    if set(payload) - {"schema","claims","metadata"}:
        raise ValueError("Unknown top-level claim fields.")
    metadata=payload.get("metadata",{})
    if not isinstance(metadata,dict):
        raise ValueError("metadata must be an object.")
    unverified=metadata.get("unverified",[])
    if not isinstance(unverified,list) or not all(isinstance(x,str) and x.strip() for x in unverified):
        raise ValueError("metadata.unverified must be an array of nonempty strings.")
    claims = payload.get("claims")
    if not isinstance(claims, list) or not claims:
        raise ValueError("claims must be a nonempty array.")
    seen = set()
    for c in claims:
        if not isinstance(c, dict) or not isinstance(c.get("id"), str) or not c["id"] or c["id"] in seen:
            raise ValueError("Each claim needs a nonempty unique string id.")
        if set(c)-{"id","statement","citations"}:
            raise ValueError(f"Claim {c['id']}: unknown field.")
        seen.add(c["id"])
        if not isinstance(c.get("statement"), str) or not c["statement"].strip():
            raise ValueError(f"Claim {c['id']}: missing statement.")
        citations = c.get("citations")
        if not isinstance(citations,list) or not citations:
            raise ValueError(f"Claim {c['id']}: citations must be a nonempty array.")
        for e in citations:
            if not isinstance(e,dict) or not isinstance(e.get("document"),str) or not e["document"]:
                raise ValueError(f"Claim {c['id']}: citation needs document id.")
            if type(e.get("page")) is not int or not isinstance(e.get("quote"),str) or not e["quote"].strip():
                raise ValueError(f"Claim {c['id']}: citation needs integer page and literal quote.")
            if set(e)-{"document","page","quote","numbers"}:
                raise ValueError(f"Claim {c['id']}: unknown citation field.")
            nums=e.get("numbers",[])
            if not isinstance(nums,list) or not all(isinstance(x,str) and x.strip() for x in nums):
                raise ValueError(f"Claim {c['id']}: numbers must be an array of nonempty strings.")
    return claims

def check_statement_numbers(statement: str,evidence: list[dict]) -> list[dict]:
    """Auto-check recognized numeric literals; flag unparsed digit fragments."""
    normalized=normalize(statement)
    tokens=numeric_tokens(normalized)
    matches={}
    for citation in evidence:
        if citation["status"]!="quote_matched":
            continue
        for item in citation.get("evidence_numeric_values",[]):
            key=(Decimal(item["value"]),item["unit"])
            source={"document":citation["document"],"page":citation["page"]}
            if source not in matches.setdefault(key,[]):
                matches[key].append(source)
    output=[]
    for token in tokens:
        locations=matches.get((token.value,token.unit),[])
        output.append({"literal":normalized[token.start:token.end],
                       "status":"present_in_matched_quote" if locations else "not_in_matched_quotes",
                       "locations":locations})
    # Unsupported numeric-looking fragments (e.g. dates, identifiers, scientific
    # notation) cannot silently turn into a pass. List original digit runs.
    for match in re.finditer(r"\d+",normalized):
        if not any(t.start<=match.start() and t.end>=match.end() for t in tokens):
            output.append({"literal":normalized[match.start():match.end()],
                           "status":"unparsed_numeric_fragment","locations":[]})
    return output

def audit(payload: dict, documents: dict[str, Document], min_quote_chars: int=8) -> dict:
    claims=validate_claims(payload)
    if not 1 <= min_quote_chars <= 100:
        raise ValueError("min_quote_chars must be between 1 and 100.")
    cache={k:v.normalized for k,v in documents.items()}
    results=[]
    counts=Counter()
    for c in claims:
        evidence=[verify_citation(e,documents,min_quote_chars,cache) for e in c["citations"]]
        for e in evidence:
            counts[e["status"]]+=1
        statement_checks=check_statement_numbers(c["statement"],evidence)
        passed=all(n["status"]=="present_in_matched_quote" for n in statement_checks) and all(e["status"]=="quote_matched" and
                   all(n["status"]=="present" for n in e["numeric_checks"]) for e in evidence)
        results.append({"id":c["id"],"statement":c["statement"],
                        "status":"evidence_checks_pass" if passed else "review_required",
                        "citations":evidence,"statement_numeric_checks":statement_checks})
    unverified=payload.get("metadata",{}).get("unverified",[])
    return {"schema":"doc-evidence-report/1",
            "scope":"Physical page, normalized literal quotation, claimed numeric literals; not semantic entailment or truth.",
            "settings":{"min_quote_chars":min_quote_chars},
            "documents":[{"id":d.id,"name":d.name,"sha256":d.sha256,
                          "page_count":len(d.pages),"unreadable_pages":[i for i,t in enumerate(cache[d.id],1) if not t]}
                         for d in documents.values()],
            "summary":{"claims":len(results),"unverified_declared":len(unverified),"evidence_checks_pass":sum(r["status"]=="evidence_checks_pass" for r in results),
                       "review_required":sum(r["status"]=="review_required" for r in results),
                       "citation_status_counts":dict(sorted(counts.items()))},
            "claims":results,"unverified_declared":unverified}
