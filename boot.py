import importlib, os, sys

ROOT = os.path.dirname(__file__)
PKG_PATH = os.path.join(ROOT, "app")
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

app = None
errors = []

# 1) app:create_app en app/__init__.py
try:
    mod = importlib.import_module("app")
    if hasattr(mod, "create_app"):
        app = mod.create_app()
except Exception as e:
    errors.append(f"app:create_app -> {e!r}")

# 2) app:app en app/__init__.py
if app is None:
    try:
        mod = importlib.import_module("app")
        if hasattr(mod, "app"):
            app = getattr(mod, "app")
    except Exception as e:
        errors.append(f"app:app -> {e!r}")

# 3) Buscar en cada archivo de app/*.py
if app is None and os.path.isdir(PKG_PATH):
    for fname in os.listdir(PKG_PATH):
        if not fname.endswith(".py") or fname.startswith("_"):
            continue
        mname = f"app.{fname[:-3]}"
        try:
            mod = importlib.import_module(mname)
            if hasattr(mod, "create_app"):
                app = mod.create_app()
                break
            if hasattr(mod, "app"):
                app = getattr(mod, "app")
                break
        except Exception as e:
            errors.append(f"{mname} -> {e!r}")

if app is None:
    raise RuntimeError("No se encontró la app de Flask. Intentos:\n" + "\n".join(errors))
