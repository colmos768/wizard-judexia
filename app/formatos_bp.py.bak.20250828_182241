from flask import Blueprint, render_template, request, flash, redirect, url_for
from werkzeug.utils import secure_filename
import os
from .validators import validate_docx

bp_formatos = Blueprint("formatos", __name__, url_prefix="/formatos")
ROOT = os.path.dirname(__file__)
BASE = os.path.join(ROOT, "static", "formatos")
CATS = ["alimentos","filiacion","divorcio","apelacion","cumplimiento","otros"]
for c in CATS: os.makedirs(os.path.join(BASE,c), exist_ok=True)

@bp_formatos.route("/")
def home():
    return render_template("formatos_home.html", cats=CATS)

@bp_formatos.route("/<cat>")
def list_by_cat(cat):
    if cat not in CATS: cat="otros"
    files = sorted([f for f in os.listdir(os.path.join(BASE,cat)) if f.lower().endswith(".docx")])
    return render_template("formatos_list.html", cat=cat, files=files)

@bp_formatos.route("/upload", methods=["GET","POST"])
def upload():
    if request.method=="POST":
        cat = request.form.get("cat","otros")
        if cat not in CATS: cat="otros"
        files = request.files.getlist("files")
        ok=0
        for f in files:
            name = secure_filename(f.filename or "")
            if not name.lower().endswith(".docx"):
                flash(f"❌ {name}: solo .docx","error"); continue
            data = f.read()
            errs, warns = validate_docx(data, doc_type=cat)
            if errs:
                flash(f"❌ {name}: "+ " | ".join(errs),"error")
                if warns: flash(f"⚠️ {name}: "+ " | ".join(warns),"warning")
                continue
            path = os.path.join(BASE,cat,name)
            with open(path,"wb") as out: out.write(data)
            ok+=1
            if warns: flash(f"⚠️ {name}: "+ " | ".join(warns),"warning")
            flash(f"✅ {name}: subido a {cat}","success")
        if ok: return redirect(url_for("formatos.list_by_cat", cat=cat))
    return render_template("formatos_upload.html", cats=CATS)
