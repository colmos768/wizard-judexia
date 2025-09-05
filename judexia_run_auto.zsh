#!/bin/zsh
set -e
set -u
set -o pipefail

APPROOT="$HOME/Desktop/judexia_wizard_web"
cd "$APPROOT" || { echo "No encuentro $APPROOT"; exit 1; }
echo "→ Buscando entrypoint Flask en: $PWD"

pick=""

# 1) app/app.py con app = Flask(...)
if [ -f app/app.py ] && grep -Eq 'app\s*=\s*Flask\(' app/app.py; then
  pick="app.app:app"
fi

# 2) app/__init__.py con def create_app()
if [ -z "$pick" ] && [ -f app/__init__.py ] && grep -Eq 'def\s+create_app\s*\(' app/__init__.py; then
  pick="app:create_app()"
fi

# 3) app.py en raíz con app = Flask(...)
if [ -z "$pick" ] && [ -f app.py ] && grep -Eq 'app\s*=\s*Flask\(' app.py; then
  pick="app:app"
fi

# 4) app.py en raíz con def create_app()
if [ -z "$pick" ] && [ -f app.py ] && grep -Eq 'def\s+create_app\s*\(' app.py; then
  pick="app:create_app()"
fi

if [ -z "$pick" ]; then
  echo "❌ No pude detectar entrypoint automáticamente."
  echo "Prueba manualmente (en este orden):"
  echo '  PYTHONPATH="$PWD" flask --app app.app:app --debug run -p 8010'
  echo '  PYTHONPATH="$PWD" flask --app "app:create_app()" --debug run -p 8010'
  echo '  PYTHONPATH="$PWD" flask --app app:app --debug run -p 8010'
  echo '  PYTHONPATH="$PWD" flask --app "app:create_app()" --debug run -p 8010'
  exit 1
fi

echo "✅ Detectado: $pick"
pkill -f "flask|gunicorn" 2>/dev/null || true
PYTHONPATH="$PWD" flask --app "$pick" --debug run -p 8010
