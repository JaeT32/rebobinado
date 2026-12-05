#!/bin/sh
# Regenera la demo (docs/index.html) a partir del chat inventado de ejemplo.
set -e
cd "$(dirname "$0")/.."
S=.claude/skills/rebobinado/scripts/rebobinado.py
python3 examples/generar_chat_ejemplo.py > examples/chat-ejemplo.txt
python3 "$S" prepare examples/chat-ejemplo.txt --out examples/demo
python3 "$S" build --out examples/demo --humor examples/humor-ejemplo.json --html docs/index.html
