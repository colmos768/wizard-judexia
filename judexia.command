#!/bin/zsh
cd "$(dirname "$0")"

# 1. Crear/activar entorno virtual
if [ ! -d "venv" ]; then
  python3 -m venv venv
fi
source venv/bin/activate

# 2. Instalar dependencias si faltan
pip install -r requirements.txt --quiet

# 3. Variables Flask
export FLASK_APP=app.app:app
export FLASK_DEBUG=1

# 4. Puerto
PORT=8010
if lsof -iTCP:$PORT -sTCP:LISTEN >/dev/null 2>&1; then
  echo "⚠️ Puerto $PORT ocupado, usando 8011"
  PORT=8011
fi

# 5. Lanzar
echo "🚀 Abriendo Judexia Wizard en http://127.0.0.1:$PORT ..."
open "http://127.0.0.1:$PORT" 2>/dev/null || true
flask run -p $PORT
