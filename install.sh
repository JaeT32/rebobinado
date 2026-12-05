#!/bin/sh
# Instala la skill de Rebobinado para Claude Code en ~/.claude/skills/rebobinado
#   ./install.sh          copia la skill (puedes borrar este repo después)
#   ./install.sh --link   enlace simbólico (se actualiza con git pull)
#   ./install.sh --uninstall
set -e
SRC="$(cd "$(dirname "$0")" && pwd)/.claude/skills/rebobinado"
DEST_DIR="${CLAUDE_CONFIG_DIR:-$HOME/.claude}/skills"
DEST="$DEST_DIR/rebobinado"

case "${1:-}" in
  --uninstall)
    rm -rf "$DEST"
    echo "Skill desinstalada de $DEST"
    exit 0 ;;
  --link|"") ;;
  *) echo "Uso: $0 [--link|--uninstall]"; exit 1 ;;
esac

command -v python3 >/dev/null 2>&1 || { echo "Hace falta python3 (3.9 o superior)."; exit 1; }
mkdir -p "$DEST_DIR"
if [ -e "$DEST" ] || [ -L "$DEST" ]; then
  # La copia va fuera de skills/ para que Claude Code no la cargue como otra skill.
  BACKUP="$DEST_DIR/../rebobinado-skill-anterior-$(date +%Y%m%d%H%M%S)"
  mv "$DEST" "$BACKUP"
  echo "Había una versión anterior: movida a $BACKUP"
fi
if [ "${1:-}" = "--link" ]; then
  ln -s "$SRC" "$DEST"
  echo "Skill enlazada: $DEST -> $SRC"
else
  cp -R "$SRC" "$DEST"
  find "$DEST" -name __pycache__ -type d -prune -exec rm -rf {} +
  echo "Skill copiada en $DEST"
fi
echo "Abre Claude Code y di, por ejemplo: «hazme el rebobinado de este chat: ~/Descargas/chat.zip»"
