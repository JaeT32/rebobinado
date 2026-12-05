#!/bin/sh
# Ejecuta todos los tests. El de navegador necesita Node ≥ 22 y Google Chrome/Chromium.
set -e
cd "$(dirname "$0")/.."
python3 -m unittest discover -s tests "$@"
if command -v node >/dev/null 2>&1 && { command -v google-chrome >/dev/null 2>&1 || [ -n "$CHROME" ]; }; then
  echo
  echo "Verificación en Chrome headless (390×844):"
  node tests/browser_check.mjs docs/index.html
else
  echo "(Sin Node o Chrome: se salta la verificación en navegador.)"
fi
