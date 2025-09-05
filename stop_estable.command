#!/bin/zsh
set -e
if lsof -ti tcp:8011 >/dev/null 2>&1; then
  lsof -ti tcp:8011 | xargs -r kill
  echo "🛑 Detenido Flask en 8011."
else
  echo "ℹ️ No hay proceso escuchando en 8011."
fi
