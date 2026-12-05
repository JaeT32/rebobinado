"""Agentes de terminal que el lanzador sabe usar en modo no interactivo.

Cada agente se ejecuta con la carpeta de trabajo como directorio actual y con los
permisos más estrechos que permite su CLI: leer stats.json y muestra.txt y escribir
humor.json en esa carpeta. El chat original nunca se le pasa.

«tested» indica si las flags se han comprobado contra el `--help` real de la CLI.
Las de los agentes no probados están sacadas de su documentación y pueden cambiar.
"""
from __future__ import annotations

import json
import shutil
from dataclasses import dataclass, field
from typing import Callable


@dataclass
class Agent:
    id: str
    name: str
    binary: str
    tested: bool
    build: Callable[[str, str, str], list[str]]  # (binario, prompt, carpeta) -> argv
    env: dict[str, str] = field(default_factory=dict)
    permissions: str = ""  # explicación para el usuario
    aliases: tuple[str, ...] = ()
    # inline=True: el agente no toca ficheros. Recibe stats.json y muestra.txt dentro del prompt
    # (por stdin) y su respuesta final, que se guarda en ANSWER_FILE, es el contenido de humor.json.
    inline: bool = False

    def command(self, prompt: str, workdir: str, binary: str | None = None) -> list[str]:
        return self.build(binary or self.binary, prompt, workdir)


def _claude(b, prompt, workdir):
    # --restricted: sin Bash ni WebFetch, herramientas de ficheros confinadas al directorio de trabajo
    # y sin cargar ajustes de usuario ni de proyecto. --tools deja solo leer y escribir.
    return [b, "-p", prompt, "--restricted", "--tools", "Read,Write,Edit",
            "--permission-mode", "acceptEdits", "--strict-mcp-config", "--no-session-persistence"]


ANSWER_FILE = "respuesta-agente.txt"


def _codex(b, prompt, workdir):
    # Modo en línea: sandbox de solo lectura (no necesita ejecutar nada), prompt por stdin («-»)
    # y la última respuesta del modelo a un fichero. Así funciona también donde el sandbox de
    # Linux (bubblewrap) no puede crear espacios de nombres, como Ubuntu 24.04 por defecto.
    return [b, "exec", "--sandbox", "read-only", "--skip-git-repo-check", "--ephemeral",
            "-C", workdir, "-o", f"{workdir}/{ANSWER_FILE}", "-"]


def _gemini(b, prompt, workdir):
    # Prompt posicional = modo no interactivo. auto_edit aprueba solo las ediciones de ficheros
    # (dentro del espacio de trabajo, que es la carpeta actual); los comandos de shell no se aprueban.
    return [b, "--approval-mode", "auto_edit", prompt]


def _opencode(b, prompt, workdir):
    return [b, "run", "--dir", workdir, prompt]


def _cursor(b, prompt, workdir):
    # Sin probar: --force permite escribir ficheros en modo -p según la documentación de Cursor.
    return [b, "-p", "--output-format", "text", "--force", prompt]


OPENCODE_PERMISSIONS = json.dumps({
    "permission": {"edit": "allow", "read": "allow", "bash": "deny", "webfetch": "deny",
                   "external_directory": "deny"},
})

AGENTS: list[Agent] = [
    Agent("claude", "Claude Code", "claude", True, _claude,
          permissions="modo --restricted: solo Read/Write/Edit dentro de la carpeta de trabajo; sin shell ni web"),
    Agent("codex", "Codex CLI", "codex", True, _codex, inline=True,
          permissions="sandbox read-only y sin ficheros: recibe la muestra en el prompt y responde con el JSON"),
    Agent("gemini", "Gemini CLI", "gemini", True, _gemini,
          permissions="approval-mode auto_edit: aprueba solo ediciones en la carpeta de trabajo; no ejecuta comandos"),
    Agent("opencode", "OpenCode", "opencode", True, _opencode,
          env={"OPENCODE_CONFIG_CONTENT": OPENCODE_PERMISSIONS},
          permissions="permisos por configuración: editar sí; shell, web y carpetas externas, no"),
    Agent("cursor", "Cursor Agent", "cursor-agent", False, _cursor, aliases=("cursor-agent",),
          permissions="--force para poder escribir (sin probar: revisa su configuración de permisos)"),
]


def by_id(agent_id: str) -> Agent | None:
    for a in AGENTS:
        if agent_id in (a.id, a.binary, *a.aliases):
            return a
    return None


def detect(path: str | None = None) -> list[tuple[Agent, str]]:
    """Agentes instalados (en el PATH dado o en el del sistema) con la ruta del binario."""
    found = []
    for a in AGENTS:
        where = shutil.which(a.binary, path=path)
        if where:
            found.append((a, where))
    return found
