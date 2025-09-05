from flask import Blueprint, current_app, request, abort, render_template, send_file
import os, io, re, zipfile, html
from urllib.parse import quote
try:
    from docx import Document
except Exception:
    Document = None

bp = Blueprint("patch_plantillas", __name__)

def _base_dir():
    base = current_app.config.get("PLANTILLAS_DIR")
    if not base:
        base = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'plantillas'))
    return base

def _resolve_docx(rel):
    base = os.path.abspath(_base_dir())
    rel = (rel or '').split('?',1)[0].split('#',1)[0].lstrip('/\\')
    for tok in ('http://','https://'):
        if tok in rel:
            rel = rel.split(tok,1)[0]
    abs_path = os.path.abspath(os.path.normpath(os.path.join(base, rel)))
    if not abs_path.startswith(base + os.sep):
        return None
    if not os.path.exists(abs_path):
        alt = os.path.join(base, os.path.basename(rel))
        if os.path.exists(alt):
            abs_path = alt
        else:
            return None
    return abs_path

def _extract_placeholders(docx_path):
    text = ""
    with zipfile.ZipFile(docx_path) as z:
        for n in z.namelist():
            if n.startswith("word/") and n.endswith(".xml"):
                data = z.read(n).decode("utf-8","ignore")
                text += "\n" + re.sub(r"<[^>]+>","",data)
    found = re.findall(r"\{\{\s*([^\{\}]+?)\s*\}\}", text)
    seen=set(); out=[]
    for f in found:
        key = re.sub(r"[^A-Za-z0-9_\.:-]+","_", f.strip()).strip("_")
        if key and key not in seen:
            seen.add(key); out.append(key)
    return out

def _fill_docx(docx_path, mapping):
    if Document is None:
        raise RuntimeError("Falta python-docx (pip install python-docx)")
    doc = Document(docx_path)
    def _repl_para(p):
        full = "".join(r.text for r in p.runs)
        changed = False
        for k,v in mapping.items():
            patt = re.compile(r"\{\{\s*"+re.escape(k)+r"\s*\}\}")
            if patt.search(full):
                full = patt.sub(str(v), full); changed = True
        if changed:
            for r in p.runs: r.text = ""
            if p.runs: p.runs[0].text = full
            else: p.add_run(full)
    for p in doc.paragraphs: _repl_para(p)
    for t in doc.tables:
        for row in t.rows:
            for cell in row.cells:
                for p in cell.paragraphs: _repl_para(p)
    bio = io.BytesIO(); doc.save(bio); bio.seek(0)
    return bio

def _docx_preview(docx_path, mapping, back_href='/plantillas/'):
    with zipfile.ZipFile(docx_path) as z:
        try:
            xml = z.read('word/document.xml').decode('utf-8','ignore')
        except KeyError:
            xml = "".join(z.read(n).decode('utf-8','ignore') for n in z.namelist() if n.startswith('word/') and n.endswith('.xml'))
    for k,v in mapping.items():
        xml = re.sub(r"\{\{\s*"+re.escape(k)+r"\s*\}\}", str(v), xml)
    xml = re.sub(r'</w:p[^>]*>', '\n\n', xml)
    xml = re.sub(r'<[^>]+>', '', xml)
    xml = re.sub(r'\n{3,}', '\n\n', xml).strip()
    esc = html.escape(xml)
    body = '<p>' + esc.replace('\n\n','</p><p>').replace('\n','<br>') + '</p>'
    return "<!doctype html><meta charset='utf-8'><title>Vista previa</title><link rel='stylesheet' href='/static/judexia.css'>" \
       "<h2>Vista previa</h2>" + body + "<p><a href='" + html.escape(back_href, quote=True) + "'>Volver</a></p>"

@bp.route("/plantillas/usar/<path:relpath>", methods=["GET","POST"])
@bp.route("/plantillas/usar/<path:filename>", methods=["GET","POST"])  # compat con enlaces antiguos
def usar_plantilla(relpath=None, filename=None):
    rel = relpath or filename or ""
    path = _resolve_docx(rel)
    if not path: abort(404)

    if request.args.get("raw") == "1":
        return send_file(path, as_attachment=False)

    if request.method == "GET":
        ph = _extract_placeholders(path)
        return render_template("usar_formulario.html", name=os.path.basename(path), placeholders=ph)

    mapping = {k:v for k,v in (dict(request.form) or {}).items() if v and k != "preview"}
    if request.form.get("preview"):
        return _docx_preview(path, mapping, back_href="/plantillas/usar/" + quote(rel))

    bio = _fill_docx(path, mapping)
    return send_file(bio, as_attachment=True,
        download_name=os.path.splitext(os.path.basename(path))[0] + "_relleno.docx",
        mimetype="application/vnd.openxmlformats-officedocument.wordprocessingml.document")
