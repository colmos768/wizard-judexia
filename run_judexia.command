#!/bin/zsh
set -e

# Ir a la carpeta del script (funciona por doble clic)
DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$DIR"

# Preparar logs
mkdir -p "salidas/logs"
TS="$(date '+%Y-%m-%d_%H-%M-%S')"
LOG="salidas/logs/flask_$TS.log"

# Asegurar venv
if [ ! -d "venv" ]; then
  /usr/bin/env python3 -m venv venv || /usr/bin/env python -m venv venv
  source venv/bin/activate
  pip install --upgrade pip
  [ -f requirements.txt ] && pip install -r requirements.txt || true
else
  source venv/bin/activate
fi

# Variables Flask
export FLASK_APP=app.app:app
export PYTHONUNBUFFERED=1

# Matar restos anteriores (por si quedó algo)
pkill -f "flask|gunicorn" >/dev/null 2>&1 || true

# Abrir navegador en segundo plano
( sleep 2; open "http://127.0.0.1:8010" ) >/dev/null 2>&1 &

echo "=== Judexia Wizard: iniciando en :8010  |  $(date) ===" | tee -a "$LOG"
flask --app "$FLASK_APP" --debug run -p 8010 2>&1 | tee -a "$LOG"
