import zipfile, re, io
from lxml import etree
from .placeholder_config import PLACEHOLDERS_WHITELIST, MIN_REQUIRED

W = {"w":"http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
PH_RX = re.compile(r"\{\{\s*([A-Z0-9_]+)\s*\}\}")

def _read_parts(b):
    with zipfile.ZipFile(io.BytesIO(b)) as z:
        return {n: z.read(n) for n in z.namelist() if n.startswith("word/") and n.endswith(".xml")}

def _paras(xml_bytes):
    root = etree.fromstring(xml_bytes)
    for p in root.xpath("//w:p", namespaces=W):
        yield "".join((t.text or "") for t in p.xpath(".//w:t", namespaces=W))

def _idx_derecho(paragraphs):
    for i, t in enumerate(paragraphs):
        if (t or "").strip().upper().startswith("EL DERECHO"):
            return i
    return None

def _extract_placeholders(text):
    return set(m.group(1) for m in PH_RX.finditer(text or ""))

def validate_docx(file_bytes: bytes, doc_type="default"):
    errs, warns = [], []
    parts = _read_parts(file_bytes)
    if "word/document.xml" not in parts:
        return ["Estructura DOCX inválida (no document.xml)"], []

    paras = list(_paras(parts["word/document.xml"]))
    idx_der = _idx_derecho(paras)

    found = set()
    for i, t in enumerate(paras):
        phs = _extract_placeholders(t)
        found |= phs
        if idx_der is not None and i >= idx_der and phs:
            warns.append(f"Placeholders dentro de 'EL DERECHO' (párrafo {i+1}): {', '.join(sorted(phs))}")

    invalid = [p for p in found if p not in PLACEHOLDERS_WHITELIST]
    if invalid:
        errs.append("Placeholders no permitidos: " + ", ".join(sorted(invalid)))

    required = MIN_REQUIRED.get(doc_type, MIN_REQUIRED["default"])
    missing = [r for r in required if r not in found]
    if missing:
        errs.append("Faltan placeholders mínimos: " + ", ".join(sorted(missing)))

    return errs, warns
