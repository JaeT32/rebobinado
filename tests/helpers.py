"""Utilidades comunes de los tests: rutas y acceso al paquete de la skill."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / ".claude" / "skills" / "rebobinado" / "scripts"
FIXTURES = Path(__file__).resolve().parent / "fixtures"
EXAMPLE_CHAT = ROOT / "examples" / "chat-ejemplo.txt"
EXAMPLE_HUMOR = ROOT / "examples" / "humor-ejemplo.json"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))
