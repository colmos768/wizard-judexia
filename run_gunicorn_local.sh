#!/bin/zsh
set -e
cd "$(dirname "$0")"

# 0) Venv + gunicorn
if [ ! -d "venv" ]; then python3 -m venv venv; fi
source venv/bin/activate
python -m pip install --upgrade pip
pip install gunicorn >/dev/null

# 1) Variables mínimas (login básico + secret)
export BASIC_USER=${BASIC_USER:-admin}
export BASIC_PASS=${BASIC_PASS:-admin}
export SECRET_KEY=${SECRET_KEY:-dev-$(python - <<'PY'
import os, binascii; print(binascii.hexlify(os.urandom(16)).decode())
PY
)}

# 2) Detecta si existe create_app; genera wsgi.py sin romper nada
ENTRY="wsgi:app"
if grep -R --line-number "def create_app" app 2>/dev/null | grep -q create_app; then
  cat > wsgi.py <<'PY'
from app.app import create_app
app = create_app()
PY
else
  cat > wsgi.py <<'PY'
from app.app import app
PY
fi

# 3) Puerto
PORT=${PORT:-8011}
if lsof -iTCP:$PORT -sTCP:LISTEN >/dev/null 2>&1; then
  echo "⚠️ Puerto $PORT ocupado, usando 8012"
  PORT=8012
fi

echo "🚀 Gunicorn en http://127.0.0.1:$PORT  (Ctrl+C para salir)"
exec gunicorn -w 2 -k gthread --threads 4 --timeout 120 -b 127.0.0.1:$PORT "$ENTRY"
