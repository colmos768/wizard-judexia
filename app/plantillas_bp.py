import io, zipfile, mimetypes
from flask import send_file
from flask import render_template, send_file
from flask import current_app, request, abort
import os
from markupsafe import Markup
from markupsafe import Markup
import os, io, re
from flask import Blueprint, current_app, render_template, request, redirect, url_for, send_file
from docx import Document

from flask import Blueprint
bp = Blueprint('plantillas', __name__, url_prefix='/plantillas')
bp_plantillas = Blueprint("plantillas", __name__)

def _base_dir():
    return os.path.abspath(os.path.join(current_app.root_path, os.pardir, "plantillas"))

def _extract_placeholders_any(doc_path):
    doc = Document(doc_path)
    blobs=[]
    for p in doc.paragraphs: blobs.append(p.text)
    for t in doc.tables:
        for r in t.rows:
            for c in r.cells:
                for p in c.paragraphs: blobs.append(p.text)
    raw = re.findall(r"\{\{\s*([^}]+?)\s*\}\}", "\n".join(blobs))
    keys, seen = [], set()
    for r in raw:
        token = r.strip()
        if token and token not in seen:
            seen.add(token)
            input_name = re.sub(r"\W+", "_", token).strip("_").lower()
            keys.append({"token": token, "input": input_name})
    return keys

def _replace_docx_tokens(doc, mapping):
    def rep_runs(par):
        for run in par.runs:
            txt = run.text
            for token, val in mapping.items():
                for pat in (f"{{{{{token}}}}}", f"{{{{ {token} }}}}"):
                    if pat in txt: txt = txt.replace(pat, val)
            run.text = txt
    for p in doc.paragraphs: rep_runs(p)
    for t in doc.tables:
        for r in t.rows:
            for c in r.cells:
                for p in c.paragraphs: rep_runs(p)

def index():
    base = _base_dir()
    os.makedirs(base, exist_ok=True)
    files = sorted([f for f in os.listdir(base) if f.lower().endswith((".docx",".doc"))])
    return render_template("plantillas/index.html", files=files)

@bp.route('/usar/<path:relpath>', methods=['GET','POST'])

@bp.route('/usar/<path:filename>', methods=['GET','POST'])
@bp.route('/usar/<path:relpath>', methods=['GET','POST'])
def usar(relpath=None, filename=None, **kw):
    
    rel = relpath or filename
    if rel is None:
        rel = ''
    relpath = filename = rel
# --- Rama temprana: Vista previa ---
    from flask import request, render_template, abort
    if request.method == 'POST' and (request.form.get('accion') == 'preview' or request.form.get('action') == 'preview'):
        form = request.form.to_dict(flat=True)
        mapping = {k: (v or '').strip() for k, v in form.items() if k not in ('accion','action')}
        from pathlib import Path as _P
        root = _P(__file__).resolve().parents[1]
        tpl = root / 'plantillas' / filename
        if not tpl.exists():
            abort(404, description=f'Plantilla no encontrada: {filename}')
        html = _render_preview_html(tpl, mapping)
    # Construir ruta segura desde la URL
    rel = relpath
    rel = rel.lstrip("/")
    base = current_app.config.get("PLANTILLAS_DIR") or os.path.join(current_app.root_path, "plantillas")
    full = os.path.join(base, rel)
    if not os.path.isfile(full):
        abort(404)
    return render_template("plantillas/previa.html", rel=rel, is_caj=("caj" in rel.lower()))
    return html
    render_template('plantillas/previa.html', filename=filename, html=html)
    # --- Fin rama temprana ---
    base = _base_dir()
    safe_rel = os.path.normpath(filename).lstrip("/\\")
    path = os.path.abspath(os.path.join(base, safe_rel))
    if not os.path.isfile(path): return redirect(url_for("plantillas.listar"))
    keys = _extract_placeholders_any(path)
    from flask import request, send_file, abort
    if request.method == 'POST':
        form = request.form.to_dict(flat=True)
        # mapear keys → valores
        mapping = {}
        keys = locals().get('keys') or []
        def pick_name(item):
            if isinstance(item, dict):
                return item.get('token') or item.get('input') or str(item)
            return str(item)
        for it in keys:
            name = pick_name(it)
            mapping[name] = form.get(name, '').strip()
        # rutas
        from pathlib import Path
        root = Path(__file__).resolve().parents[1]
        template_dir = root / 'plantillas'
        tpl = template_dir / filename
        if not tpl.exists():
            abort(404, description=f"Plantilla no encontrada: {filename}")
        out_dir = root / 'salidas'
        out_dir.mkdir(exist_ok=True)
        out = out_dir / (Path(filename).stem + '_Relleno.docx')
        _generate_docx(tpl, mapping, out)
        return send_file(out, as_attachment=True, download_name=out.name, mimetype='application/vnd.openxmlformats-officedocument.wordprocessingml.document')

    return render_template("plantillas/usar.html", filename=filename, keys=keys)

def generar(filename):
    base = _base_dir()
    safe_rel = os.path.normpath(filename).lstrip("/\\")
    path = os.path.abspath(os.path.join(base, safe_rel))
    if not os.path.isfile(path): return redirect(url_for("plantillas.listar"))
    keys = _extract_placeholders_any(path)
    mapping = {k["token"]: request.form.get(k["input"], "") for k in keys}
    doc = Document(path)
    _replace_docx_tokens(doc, mapping)
    buf = io.BytesIO(); doc.save(buf); buf.seek(0)
    out = os.path.splitext(os.path.basename(filename))[0] + "_completado.docx"
    return send_file(buf, as_attachment=True, download_name=out,
        mimetype="application/vnd.openxmlformats-officedocument.wordprocessingml.document")

@bp.route('/', methods=['GET'])
@bp.route('/', methods=['GET'])
def listar():
    import os
    from pathlib import Path
    from flask import render_template

    root = Path(__file__).resolve().parents[1]
    carpeta = root / 'plantillas'
    carpeta.mkdir(exist_ok=True)
    archivos = sorted([f.name for f in carpeta.glob('*.docx') if '_relleno' not in f.name.lower()])

    return render_template('plantillas/listar.html', archivos=archivos)


def _generate_docx(template_path, mapping, out_path):
    import zipfile, io
    from pathlib import Path

    def _apply(xml_bytes, mapping):
        xml = xml_bytes.decode('utf-8')
        for k, v in mapping.items():
            for pat in (f"{{{{{k}}}}}", f"<<{k}>>"):
                xml = xml.replace(pat, v)
        return xml.encode('utf-8')

    with zipfile.ZipFile(template_path, 'r') as zin, zipfile.ZipFile(out_path, 'w') as zout:
        members = zin.infolist()
        parts = {
            'word/document.xml',
            'word/header1.xml', 'word/header2.xml', 'word/header3.xml',
            'word/footer1.xml', 'word/footer2.xml', 'word/footer3.xml',
        }
        existing = {m.filename for m in members}
        for m in members:
            data = zin.read(m.filename)
            if m.filename in parts and m.filename in existing:
                data = _apply(data, mapping)
            zout.writestr(m, data)


def _render_preview_html(template_path, mapping):
    import io, zipfile
    try:
        pass
    except Exception:
        filled = "\\n".join(f"- {k}: {v}" for k, v in mapping.items())
        return "<pre style='white-space:pre-wrap'>" + filled + "</pre>"
    mem = io.BytesIO()
    with zipfile.ZipFile(template_path, 'r') as zin, zipfile.ZipFile(mem, 'w') as zout:
        def apply(xml_bytes):
            xml = xml_bytes.decode('utf-8')
            for k, v in mapping.items():
                for pat in (f"{{{{{k}}}}}", f"<<{k}>>"):
                    xml = xml.replace(pat, v)
            return xml.encode('utf-8')
        for m in zin.infolist():
            data = zin.read(m.filename)
            if m.filename in {'word/document.xml','word/header1.xml','word/header2.xml','word/header3.xml','word/footer1.xml','word/footer2.xml','word/footer3.xml'}:
                data = apply(data)
            zout.writestr(m, data)
    mem.seek(0)
    style_map = "p[style-name='Textoindependiente'] => p"
    return result.value


def docx_to_html(path):
    doc = Document(path)
    return ''.join(f'<p>{p.text}</p>' for p in doc.paragraphs)

@bp.get("/plantillas/descargar/<path:rel>")
def descargar(rel):
    base = current_app.config.get("PLANTILLAS_DIR") or os.path.join(current_app.root_path, "plantillas")
    full = os.path.join(base, rel)
    if not os.path.isfile(full):
        abort(404)
    return send_file(full, as_attachment=True, download_name=os.path.basename(full))  # __DOWNLOAD_SENTINEL__

def docx_to_html_inline(path):
    with open(path, "rb") as f:
        return res.value

