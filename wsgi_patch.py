import importlib, os
from flask import Flask

def load_app():
    for target in ("app.app:create_app","app.app:app","app:create_app","app:app"):
        mod, attr = target.split(":")
        try:
            m = importlib.import_module(mod)
        except Exception:
            continue
        obj = getattr(m, attr, None)
        if callable(obj):
            try:
                a = obj()
                if isinstance(a, Flask):
                    return a
            except Exception:
                pass
        if isinstance(obj, Flask):
            return obj
    raise RuntimeError("No pude localizar la app Flask.")

app = load_app()

# registra el formulario 'usar' si está disponible
try:
    from app.patch_usar import bp as patch_bp
    app.register_blueprint(patch_bp)
except Exception as e:
    print("WARN patch_plantillas:", e)

@app.get("/__healthz")
def __healthz():
    return "ok", 200


@app.get("/__selfcheck")
def __selfcheck():
    import os
    base = app.config.get('PLANTILLAS_DIR')
    if not base:
        # fallback robusto: /app/plantillas en contenedor o ./plantillas local
        cand = "/app/plantillas"
        base = cand if os.path.isdir(cand) else os.path.abspath(os.path.join(os.path.dirname(__file__), "plantillas"))
        app.config['PLANTILLAS_DIR'] = base
    count = 0
    if os.path.isdir(base):
        for root,_,files in os.walk(base):
            count += sum(1 for f in files if f.lower().endswith(".docx"))
    body = f"PLANTILLAS_DIR={base}\nDOCX={count}\n"
    return body, 200, {"Content-Type":"text/plain; charset=utf-8"}


from flask import jsonify
import os, fnmatch


from flask import jsonify, make_response
import os, fnmatch, re as _re

@app.get("/api/categorias")
def api_categorias():
    # Base segura
    base = app.config.get("PLANTILLAS_DIR")
    if not base:
        cand = "/app/plantillas"
        base = cand if os.path.isdir(cand) else os.path.abspath(os.path.join(os.path.dirname(__file__), "plantillas"))
        app.config["PLANTILLAS_DIR"] = base

    cats = []
    if os.path.isdir(base):
        for entry in sorted(os.scandir(base), key=lambda e: e.name.lower()):
            if entry.is_dir():
                # cuenta .docx (recursivo)
                total = 0
                for root,_,files in os.walk(entry.path):
                    total += sum(1 for f in files if fnmatch.fnmatch(f.lower(), "*.docx"))
                # slug normalizado (por si hay espacios o mayúsculas)
                slug = entry.name
                slug_norm = _re.sub(r"[^a-z0-9]+", "-", slug.lower()).strip("-")
                item = {
                    "name": slug,                 # visible
                    "title": slug,                # alias
                    "slug": slug,                 # original (lo usa /categoria/<slug>)
                    "slug_norm": slug_norm,       # normalizado
                    "href": f"/categoria/{slug}", # link
                    "count": total,               # principal
                    "templatesCount": total,      # alias
                    "plantillas": total           # alias
                }
                cats.append(item)

    payload = {"categorias": cats, "categories": cats, "ok": True}
    resp = make_response(jsonify(payload), 200)
    resp.headers["Cache-Control"] = "no-store"
    return resp


from flask import session, redirect

@app.get("/logout")
def __logout():
    try:
        session.clear()
    except Exception:
        pass
    return redirect("/plantillas/", code=302)
