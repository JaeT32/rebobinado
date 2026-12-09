"""Agentes de terminal que el lanzador sabe usar en modo no interactivo.

Cada agente se ejecuta con la carpeta de trabajo como directorio actual y con los
permisos más estrechos que permite su CLI: leer stats.json y muestra.txt y escribir
humor.json en esa carpeta. El chat original nunca se le pasa.

Solo están los agentes probados de principio a fin con la CLI real (lanzador → humor.json
válido → página). «tested» queda para marcar integraciones nuevas mientras se prueban.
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
    # Solo en modo en línea: cómo llega el prompt y de dónde sale la respuesta.
    # stdin_prompt=False → el prompt va como argumento (tope de Linux: 128 KiB por argumento).
    # answer_on_stdout=True → la salida estándar del agente es la respuesta (se guarda en ANSWER_FILE).
    stdin_prompt: bool = True
    answer_on_stdout: bool = False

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


def _opencode(b, prompt, workdir):
    return [b, "run", "--dir", workdir, prompt]


# Antigravity CLI no admite reglas por carpeta que funcionen junto a una denegación general
# (la denegación gana), así que va en modo en línea con todas las herramientas de ficheros,
# comandos y MCP denegadas. Ajustes solo para esta sesión: --settings no se guarda nunca.
AGY_SETTINGS = json.dumps({
    "permissions": {"allow": [], "deny": ["command(*)", "read_file(*)", "write_file(*)",
                                          "edit_file(*)", "mcp(*)"]},
    "allowNonWorkspaceAccess": False,
}, separators=(",", ":"))


def _agy(b, prompt, workdir):
    # -p tiene que ir al final y seguido del prompt (agy no lee el prompt por stdin).
    return [b, "--mode", "accept-edits", "--disable-slash-commands", "--settings", AGY_SETTINGS,
            "--output-format", "text", "-p", prompt]


# El modo no interactivo de copilot deniega por defecto lo que necesitaría confirmación,
# pero eso no cubre permisos persistidos del usuario (~/.copilot), variables de entorno
# heredadas (COPILOT_ALLOW_ALL) ni plugins. Por eso: reglas --deny-tool explícitas (ganan
# sobre cualquier allow, incluso --allow-all), MCP integrados desactivados, sin instrucciones
# personalizadas (AGENTS.md) ni plugins del usuario, y estas variables neutralizadas.
COPILOT_ENV = {
    "COPILOT_ALLOW_ALL": "false",        # ni permisos heredados del entorno ni confianza de carpeta
    "COPILOT_ASSISTED_APPROVAL": "false",  # sin juez probabilístico que apruebe herramientas
    "COPILOT_PLUGIN_DIR_ONLY": "1",      # no cargar plugins del usuario
}


def _copilot(b, prompt, workdir):
    # Modo en línea: el prompt entra por stdin y la respuesta por stdout (--silent).
    # Deniega en limpio shell, ficheros (leer y escribir), web y memoria; el modelo
    # solo ve lo que hay en el prompt. --deny-tool es variádico: va al final.
    return [b, "--disable-builtin-mcps", "--no-custom-instructions", "--no-ask-user", "--silent",
            "--deny-tool", "shell", "write", "read", "url", "memory"]


OPENCODE_PERMISSIONS = json.dumps({
    "permission": {"edit": "allow", "read": "allow", "bash": "deny", "webfetch": "deny",
                   "external_directory": "deny"},
})

AGENTS: list[Agent] = [
    Agent("claude", "Claude Code", "claude", True, _claude,
          permissions="modo --restricted: solo Read/Write/Edit dentro de la carpeta de trabajo; sin shell ni web"),
    Agent("codex", "Codex CLI", "codex", True, _codex, inline=True,
          permissions="sandbox read-only y sin ficheros: recibe la muestra en el prompt y responde con el JSON"),
    Agent("opencode", "OpenCode", "opencode", True, _opencode,
          env={"OPENCODE_CONFIG_CONTENT": OPENCODE_PERMISSIONS},
          permissions="permisos por configuración: editar sí; shell, web y carpetas externas, no"),
    Agent("agy", "Antigravity CLI", "agy", True, _agy, aliases=("antigravity",), inline=True,
          stdin_prompt=False, answer_on_stdout=True,
          permissions="sin ficheros, comandos ni MCP (denegados en ajustes de sesión): recibe la muestra en el "
                      "prompt y responde con el JSON. Su búsqueda web no se puede desactivar; el prompt la prohíbe"),
    Agent("copilot", "GitHub Copilot CLI", "copilot", True, _copilot, inline=True,
          answer_on_stdout=True, env=COPILOT_ENV,
          permissions="deniega en limpio shell, ficheros, web y memoria (reglas --deny-tool explícitas), sin "
                      "MCP integrados, sin instrucciones personalizadas ni plugins del usuario y neutralizando "
                      "permisos heredados del entorno; recibe la muestra en el prompt por stdin y responde "
                      "con el JSON por stdout"),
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
