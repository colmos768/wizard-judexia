import shutil
import os
from pathlib import Path
from flask import Flask, redirect, request, session, url_for, render_template, jsonify, jsonify, render_template, request, redirect, url_for
BASE_DIR = Path(__file__).resolve().parent.parent
TPL_DIR = Path(os.environ.get('TPL_DIR') or (BASE_DIR / 'plantillas'))
TPL_DIR.mkdir(parents=True, exist_ok=True)
from werkzeug.security import generate_password_hash, check_password_hash
import json, secrets, functools, datetime
def create_app():
    app = Flask(__name__, template_folder='templates', static_folder='static')
    from .plantillas_bp import bp
    app.register_blueprint(bp)
    @app.route('/')
    def home():
        return redirect('/plantillas/')
    return app
app = create_app()

import os
from flask import request, Response
from werkzeug.security import generate_password_hash, check_password_hash
import json, os, secrets, functools, datetime
def _needs_auth(): return bool(os.getenv("BASIC_USER") and os.getenv("BASIC_PASS"))
def _ok(a): return a and a.username==os.getenv("BASIC_USER") and a.password==os.getenv("BASIC_PASS")




# === /JUDEXIA Login HTML ===


from flask import request, session, redirect, url_for
from werkzeug.security import generate_password_hash, check_password_hash
import json, os, secrets, functools, datetime

@app.route('/')
def index():
    return "Bienvenido a Judexia Wizard"



app.config.update(SESSION_COOKIE_SAMESITE='Lax', SESSION_COOKIE_SECURE=False)

app.secret_key = "dev-key-judexia"

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        u = (request.form.get('username') or '').strip()
        p = (request.form.get('password') or '').strip()
        if u == 'demo' and p == 'judexia':
            session.permanent = True
            session.update({'user': u or 'demo', 'username': u or 'demo', 'logged': True, 'logged_in': True, 'is_authenticated': True, 'auth': 'ok', 'usuario': u or 'demo'})
            return redirect('/plantillas/')
        return render_template('auth/login.html', error='Usuario o contraseña incorrectos.')
    return render_template('auth/login.html')
@app.route('/logout')
def logout():
    for k in ('user','username','logged','logged_in','is_authenticated','auth','usuario'):
        session.pop(k, None)
    return redirect(url_for('login'))
@app.before_request
def _guard():
    path = getattr(request, 'path', '/') or '/'
    if path.startswith('/static') or path.startswith('/favicon'):
        return
    if path in ('/login','/logout','/ingresar','/__fix_auth_if_ok'):
        return
    if session.get('user') or session.get('username') or session.get('logged') or session.get('logged_in') or session.get('is_authenticated') or session.get('auth') == 'ok' or session.get('usuario'):
        return
    return redirect(url_for('login'))

BASE_DIR = Path(__file__).resolve().parent.parent
import pathlib
PROJECT_ROOT = pathlib.Path(__file__).resolve().parents[1]
TPL_DIR.mkdir(parents=True, exist_ok=True)
ALLOWED_DOCX = {'.docx'}

from werkzeug.utils import secure_filename

@app.route('/api/plantillas/upload', methods=['POST'])
def api_plantillas_upload():
    if not (session.get('user') or session.get('logged_in') or session.get('username')):
        return jsonify(ok=False, error='No autorizado'), 401
    f = request.files.get('file')
    if not f or f.filename == '':
        return jsonify(ok=False, error='Archivo requerido'), 400
    ext = Path(f.filename).suffix.lower()
    if ext not in ALLOWED_DOCX:
        return jsonify(ok=False, error='Solo .docx'), 400
    name = secure_filename(f.filename)
    dst = TPL_DIR / name
    f.save(str(dst))
    return jsonify(ok=True, filename=name)

@app.route('/api/categorias', methods=['POST'])
def api_categorias_new():
    if not (session.get('user') or session.get('logged_in') or session.get('username')):
        return jsonify(ok=False, error='No autorizado'), 401
    data = request.get_json(silent=True) or {}
    name = (data.get('name') or '').strip()
    if not name:
        return jsonify(ok=False, error='Nombre requerido'), 400
    from werkzeug.utils import secure_filename
    safe = secure_filename(name)
    (TPL_DIR / safe).mkdir(exist_ok=True)
    return jsonify(ok=True, name=safe)


def _collect_with_meta():
    files = sorted([f for f in os.listdir(PLANTILLAS_DIR) if f.lower().endswith('.docx')])
    m = load_manifest()
    meta = {f: m["files"].get(f, {}) for f in files}
    # Recientes: ordenar por last_used desc (si existe) y tomar top 8
    recientes = sorted(
        [f for f in files if meta.get(f, {}).get("last_used")],
        key=lambda x: meta[x]["last_used"],
        reverse=True
    )[:8]
    favoritos = [f for f in files if meta.get(f, {}).get("favorite")]
    return files, meta, recientes, favoritos



# === Auth Judexia (simple) ===
app.config.setdefault("SECRET_KEY", os.environ.get("SECRET_KEY","judexia-dev-secret"))

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(BASE_DIR, '..'))
PUBLIC_PATHS = {'/api/categorias','/debug/login','/healthz','/ingresar','/login','/me'}
DATA_DIR = os.path.join(BASE_DIR, "data")
USERS_PATH = os.path.join(DATA_DIR, "users.json")

def _load_users():
    os.makedirs(DATA_DIR, exist_ok=True)
    if not os.path.exists(USERS_PATH):
        with open(USERS_PATH,"w",encoding="utf-8") as f: json.dump({},f)
    with open(USERS_PATH,"r",encoding="utf-8") as f:
        return json.load(f)

def _save_users(u):
    with open(USERS_PATH,"w",encoding="utf-8") as f:
        json.dump(u,f,ensure_ascii=False,indent=2)

def _set_cookie(resp, key, val, days=30):
    exp = datetime.datetime.utcnow() + datetime.timedelta(days=days)
    resp.set_cookie(key, val, expires=exp, httponly=True, samesite="Lax")
    return resp

def roles_required(*roles):
    def deco(fn):
        @functools.wraps(fn)
        def wrapper(*a, **kw):
            from flask import request, redirect
            email = (request.cookies.get('email') or '').lower()
            users = _load_users()
            u = users.get(email)
            if not u or (roles and u.get("role") not in roles): 
                return redirect("/login")
            return fn(*a, **kw)
        return wrapper
    return deco
# === /Auth Judexia ===


def _auth_guard():
    from flask import request, redirect
    path = request.path.rstrip("/") or "/"
    # Rutas públicas
    if path in PUBLIC_PATHS or path.startswith('/static/'):
        return None
    if path in PUBLIC_PATHS or path.startswith('/static/'):
        return None
    email = (request.cookies.get('email') or '').lower()
    sid = request.cookies.get('sid') or ''
    if not email or not sid:
        return redirect("/login")
    users = _load_users()
    u = users.get(email)
    if not u or not u.get("session_token") or u["session_token"] != sid or not u.get("enabled",True):
        return redirect("/login")
    return None

@app.before_request
def _enforce_single_session():
    import os
    from flask import session
    # Saltar SSO si está deshabilitado (default) o si ya hay sesión clásica
    if os.getenv('DISABLE_SSO','1')=='1' or session.get('logged_in') or session.get('auth')=='ok' or session.get('user') or session.get('username') or session.get('usuario'):
        return None
    r = _auth_guard()
    if r is not None:
        return r

@app.get('/healthz')
def healthz():
    return {"ok": True}


@app.get('/admin')
@roles_required('admin')
def admin_home():
    from flask import request
    users = _load_users()
    rows = []
    for email,u in sorted(users.items()):
        rows.append(f"<tr><td>{email}</td><td>{u.get('role')}</td><td>{'on' if u.get('session_token') else 'off'}</td><td>{'ok' if u.get('enabled',True) else 'off'}</td><td><a href='/admin/force_logout?email={email}'>forzar logout</a> | <a href='/admin/toggle?email={email}'>habilitar/deshabilitar</a></td></tr>")
    return "<h2>Admin — Usuarios</h2><table border=1 cellpadding=6><tr><th>Email</th><th>Rol</th><th>Sesión</th><th>Estado</th><th>Acción</th></tr>"+ "".join(rows) +"</table><p><a href='/logout'>Salir</a></p>"

@app.get('/admin/force_logout')
@roles_required('admin')
def admin_force_logout():
    from flask import request, redirect
    email = (request.args.get('email') or '').lower()
    users = _load_users()
    if email in users:
        users[email]["session_token"] = None
        _save_users(users)
    return redirect('/admin')

@app.get('/admin/toggle')
@roles_required('admin')
def admin_toggle():
    from flask import request, redirect
    email = (request.args.get('email') or '').lower()
    users = _load_users()
    if email in users:
        users[email]["enabled"] = not users[email].get("enabled", True)
        _save_users(users)
    return redirect('/admin')


@app.get('/me')
def whoami():
    from flask import request
    email = (request.cookies.get('email') or '').lower()
    sid = request.cookies.get('sid') or ''
    users = _load_users()
    u = users.get(email)
    return {
        "email": email,
        "has_cookie": bool(sid),
        "session_token_matches": bool(u and u.get("session_token")==sid),
        "role": (u or {}).get("role"),
        "enabled": (u or {}).get("enabled"),
    }


def _do_login(request):
    email = (request.form.get('email') or request.form.get('usuario') or '').strip().lower()
    pw = (request.form.get('password') or request.form.get('clave') or '').strip()
    users = _load_users()
    u = users.get(email)
    if not u or not u.get("enabled", True) or not check_password_hash(u.get("password_hash",""), pw):
        return None, "Credenciales inválidas"
    # single-session
    token = secrets.token_urlsafe(32)
    u["session_token"] = token
    users[email] = u
    _save_users(users)
    return (email, token, u.get("role")), None


@app.route('/ingresar', methods=['POST'])
def ingresar():
    from flask import request, redirect, url_for, make_response
    _login_tuple, _err = _do_login(request)
    if _login_tuple is None:
        # vuelve al form con error simple
        return "Credenciales inválidas", 401
    email, token, role = _login_tuple
    # destino
    try:
        from flask import url_for
        target = url_for('admin_home') if role=='admin' else (url_for('plantillas_index') if 'plantillas_index' in globals() else '/plantillas')
    except Exception:
        target = '/'
    resp = make_response(redirect(target))
    _set_cookie(resp, "email", email)
    _set_cookie(resp, "sid", token)
    return resp


@app.route('/debug/login', methods=['POST'])
def debug_login():
    from flask import request
    return {"form_keys": sorted(list(request.form.keys()))}
# -- Patch: endpoint para fijar cookies si falta en '/ingresar'

# === Compatibilidad: indexar symlinks de subcarpetas en la raíz (solo si faltan) ===
def _refresh_docx_symlinks():
    try:
        for root, dirs, files in os.walk(TPL_DIR):
            if str(root) == str(TPL_DIR):  # saltar raíz
                continue
            for f in files:
                if not f.lower().endswith('.docx'):
                    continue
                src = os.path.join(root, f)
                dst = os.path.join(TPL_DIR, f)
                if not os.path.exists(dst):
                    try:
                        os.symlink(src, dst)
                    except FileExistsError:
                        pass
                    except OSError:
                        # En macOS puede estar protegido; ignoramos
                        pass
    except Exception:
        # Evita que un fallo en symlinks tumbe la app
        pass


# === Categorías ===
def _list_categories():
    cats = []
    try:
        for d in sorted(os.listdir(TPL_DIR)):
            full = TPL_DIR / d
            if full.is_dir() and not d.startswith('.'):
                # contar .docx directos en la carpeta
                count = sum(1 for x in full.iterdir() if x.is_file() and str(x).lower().endswith('.docx'))
                cats.append({"name": d, "count": count})
    except Exception:
        pass
    return cats

def _safe_catname(s):
    s = (s or "").strip().replace("\\", "").replace("/", "").replace("..","")
    return s[:64]


@app.before_request
def _ensure_symlinks_index():
    # Solo para vistas de plantillas
    from flask import request as _rq
    pth = getattr(_rq, 'path', '') or ''
    if pth.startswith('/plantillas'):
        if _rq.args.get('cat'):
            return  # no aplanar si se está en una categoría
        try:
            _refresh_docx_symlinks()
        except Exception:
            pass
# === /Compat ===

@app.get('/categorias')
def categorias():
    cats = []
    from pathlib import Path
    try:
        base = TPL_DIR
        for d in sorted(base.iterdir(), key=lambda x: x.name.lower()):
            if d.is_dir():
                count = sum(1 for _ in d.rglob('*.docx'))
                cats.append({'name': d.name, 'count': count})
    except Exception:
        pass
    return render_template('categorias.html', cats=cats)


def _safe_cat_name(name:str)->str:
    name=(name or "").strip()
    assert name and len(name)<=64, "Nombre inválido"
    import re as _re
    if not _re.match(r'^[\w\-\s]+$', name): raise AssertionError("Solo letras/números/guiones/espacios")
    return name








@app.get('/api/categorias')
def api_categorias_list():
    cats = []
    try:
        for d in sorted(TPL_DIR.iterdir(), key=lambda x: x.name.lower()):
            if d.is_dir():
                cnt = sum(1 for _ in d.glob('*.docx'))
                cats.append({'name': d.name, 'count': cnt})
    except Exception:
        pass
    return jsonify(ok=True, categories=cats)

@app.post('/categorias/crear')
def categorias_crear():
    from flask import request, redirect, url_for
    name = (request.form.get('name') or '').strip()
    if name:
        (TPL_DIR / name).mkdir(parents=True, exist_ok=True)
    return redirect(url_for('categorias'))

@app.post('/categorias/eliminar')
def categorias_eliminar():
    from flask import request, redirect, url_for
    name = (request.form.get('name') or '').strip()
    p = TPL_DIR / name
    try:
        if p.exists() and p.is_dir() and next(p.iterdir(), None) is None:
            p.rmdir()
    except Exception:
        pass
    return redirect(url_for('categorias'))


@app.get('/dashboard')
def dashboard():
    cats = _list_categories()
    return render_template('dashboard.html', cats=cats)

@app.get('/categoria/<cat>')
def categoria_view(cat):
    base = TPL_DIR / cat
    files = []
    try:
        if base.exists() and base.is_dir():
            for doc in sorted(base.glob('*.docx'), key=lambda x: x.name.lower()):
                files.append({'name': doc.name, 'rel': f"{cat}/{doc.name}"})
    except Exception:
        files = []
    return render_template('plantillas_categoria.html', cat=cat, files=files)

@app.post('/categorias/renombrar')
def categorias_renombrar_in_cat():
    from flask import request, redirect, url_for
    from werkzeug.utils import secure_filename
    old = (request.form.get('old') or '').strip()
    new = (request.form.get('new') or '').strip()
    if not old or not new:
        return redirect(url_for('categorias'))
    old_s, new_s = secure_filename(old), secure_filename(new)
    src = TPL_DIR / old_s
    dst = TPL_DIR / new_s
    try:
        if src.exists() and src.is_dir() and not dst.exists():
            src.rename(dst)
    except Exception:
        pass
    return redirect(url_for('categorias'))


from flask import send_from_directory

@app.route("/plantillas/download/<path:filename>")
def download_doc(filename):
    try:
        # TPL_DIR ya existe en tu app y apunta a /plantillas
        return send_from_directory(TPL_DIR, filename, as_attachment=True)
    except Exception:
        # Seguridad básica: si algo falla no filtramos path
        from flask import abort
        return abort(404)

# registro del formulario de plantillas
try:
    from .patch_usar import bp as patch_bp
    app.register_blueprint(patch_bp)
except Exception as e:
    print("WARN patch_plantillas:", e)

# --- HOTFIX_USAR_START ---
# Forzar que el endpoint viejo 'plantillas.usar' apunte al formulario nuevo
try:
    from .patch_usar import usar_plantilla as __usar_ok
    from flask import request
    def __usar_hotfix(**kw):
        rel = kw.get('relpath') or kw.get('filename')
        if rel is None and request and getattr(request, 'view_args', None):
            rel = request.view_args.get('relpath') or request.view_args.get('filename')
        return __usar_ok(rel)
    if 'plantillas.usar' in app.view_functions:
        app.view_functions['plantillas.usar'] = __usar_hotfix
        print('✔ Hotfix: plantillas.usar → patch_plantillas.usar_plantilla')
    try:
        app.url_map.redirect_defaults = False
    except Exception:
        pass
except Exception as e:
    print('WARN hotfix usar:', e)
# --- HOTFIX_USAR_END ---

# --- HARDEN_START ---
# Blindaje: una sola ruta "usar" funcional, PLANTILLAS_DIR fijo y selfcheck.
def __harden(app):
    import os
    from flask import request
    # 1) PLANTILLAS_DIR (si no está, cae a ./plantillas)
    base = app.config.get('PLANTILLAS_DIR')
    if not base:
        base = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'plantillas'))
        app.config['PLANTILLAS_DIR'] = base

    # 2) Registrar blueprint del formulario y forzar endpoint viejo -> nuevo
    try:
        from .patch_usar import bp as patch_bp, usar_plantilla as usar_ok
        if 'patch_plantillas.usar_plantilla' not in app.view_functions:
            app.register_blueprint(patch_bp)
        if 'plantillas.usar' in app.view_functions:
            def __usar_hotfix(**kw):
                rel = kw.get('relpath') or kw.get('filename')
                if rel is None and request and getattr(request, 'view_args', None):
                    rel = request.view_args.get('relpath') or request.view_args.get('filename')
                return usar_ok(rel)
            app.view_functions['plantillas.usar'] = __usar_hotfix
            try:
                app.url_map.redirect_defaults = False
            except Exception:
                pass
    except Exception as e:
        print('WARN harden patch_usar:', e)

    # 3) Selfcheck para diagnósticos rápidos
    if '__selfcheck' not in app.view_functions:
        @app.get('/__selfcheck')
        def __selfcheck():
            import os
            base = app.config.get('PLANTILLAS_DIR', '(unset)')
            ok = os.path.isdir(base)
            count = 0
            if ok:
                for root,_,files in os.walk(base):
                    count += sum(1 for f in files if f.lower().endswith('.docx'))
            body = f'PLANTILLAS_DIR={base}\nDOCX={count}\n'
            return body, (200 if ok else 500), {'Content-Type':'text/plain; charset=utf-8'}

__harden(app)
# --- HARDEN_END ---

# --- NOAUTH_MW_START ---
# Middleware que libera /__healthz y /__selfcheck de cualquier redirección a /login
def __noauth_middleware_factory(app):
    _orig = app.wsgi_app
    def __mw(environ, start_response):
        path = environ.get('PATH_INFO','')
        if path.startswith('/__healthz') or path.startswith('/__selfcheck'):
            try:
                base = app.config.get('PLANTILLAS_DIR')
            except Exception:
                base = None
            if path.startswith('/__healthz'):
                body = b"ok"
            else:
                import os
                base = base or os.path.abspath(os.path.join(os.path.dirname(__file__), '..','plantillas'))
                count = 0
                if os.path.isdir(base):
                    for root, _, files in os.walk(base):
                        count += sum(1 for f in files if f.lower().endswith('.docx'))
                txt = f"PLANTILLAS_DIR={base}\nDOCX={count}\n"
                body = txt.encode('utf-8','ignore')
            headers=[('Content-Type','text/plain; charset=utf-8'),
                     ('Content-Length', str(len(body)))]
            start_response('200 OK', headers)
            return [body]
        return _orig(environ, start_response)
    return __mw

app.wsgi_app = __noauth_middleware_factory(app)
# --- NOAUTH_MW_END ---

# --- Hardening login (marca la sesión tras credenciales ok) ---
try:
    from flask import session, request
    @app.post("/__fix_auth_if_ok")
    def __fix_auth_if_ok():
        u = request.form.get("username") or request.args.get("username")
        p = request.form.get("password") or request.args.get("password")
        import os
        if u == os.getenv("BASIC_USER") and p == os.getenv("BASIC_PASS"):
            session['auth'] = True
            session.permanent = True
            return "ok", 200
        return "no", 401
except Exception:
    pass
# --- fin hardening ---
