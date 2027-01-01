from __future__ import annotations
import hashlib
import json
from io import BytesIO
from pathlib import Path
from .engine import Document

def sha256_file(path: Path) -> str:
    h=hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""):
            h.update(chunk)
    return h.hexdigest()

def load_document(doc_id: str, path: Path) -> Document:
    suffix=path.suffix.lower()
    raw_bytes=path.read_bytes()
    if suffix==".pdf":
        from pypdf import PdfReader
        reader=PdfReader(BytesIO(raw_bytes))
        if reader.is_encrypted:
            raise ValueError(f"Encrypted PDF not supported: {path.name}")
        pages=tuple(page.extract_text() or "" for page in reader.pages)
    elif suffix==".json":
        raw=json.loads(raw_bytes.decode("utf-8"))
        if not isinstance(raw,dict) or raw.get("schema")!="doc-evidence-pages/1":
            raise ValueError(f"{path.name}: expected doc-evidence-pages/1.")
        items=raw.get("pages")
        if not isinstance(items,list) or not all(isinstance(p,str) for p in items):
            raise ValueError(f"{path.name}: pages must be a list of strings in physical-page order.")
        pages=tuple(items)
    else:
        raise ValueError(f"Unsupported file type: {suffix}. Use PDF or page JSON.")
    if not pages:
        raise ValueError(f"No pages: {path.name}")
    return Document(doc_id,path.name,hashlib.sha256(raw_bytes).hexdigest(),pages)

def load_sources(specs: list[str]) -> dict[str,Document]:
    docs={}
    for spec in specs:
        doc_id, sep, filename=spec.partition("=")
        if not sep or not doc_id.strip() or not filename or doc_id in docs:
            raise ValueError(f"Source must be unique ID=PATH: {spec!r}")
        docs[doc_id]=load_document(doc_id,Path(filename))
    return docs
