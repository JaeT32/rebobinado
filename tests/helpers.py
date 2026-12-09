"""Utilidades comunes de los tests: rutas, acceso al paquete de la skill y agentes
falsos con PATH/PATHEXT aislados (comparten test_agents.py y test_contacts.py)."""
import contextlib
import io
import json
import os
import stat
import subprocess
import sys
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / ".claude" / "skills" / "rebobinado" / "scripts"
FIXTURES = Path(__file__).resolve().parent / "fixtures"
EXAMPLE_CHAT = ROOT / "examples" / "chat-ejemplo.txt"
EXAMPLE_HUMOR = ROOT / "examples" / "humor-ejemplo.json"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

from rebo import launcher  # noqa: E402  (tras insertar SCRIPTS en sys.path)

IS_WINDOWS = os.name == "nt"

# PATHEXT de Windows sin .PY: como el del sistema, para que un simple «nombre.py»
# no cuente como ejecutable. run_main lo fija en el entorno para no depender de la
# máquina (donde PATHEXT podría incluir .PY o quitar .CMD).
FAKE_PATHEXT = ".COM;.EXE;.BAT;.CMD;.VBS;.VBE;.JS;.JSE;.WSF;.WSH;.MSC;.CPL"

# subprocess.run real, capturado antes de que run_main() lo parchee en Windows.
_REAL_SUBPROCESS_RUN = subprocess.run


def load_json(path):
    """Lee un JSON en UTF-8: así se leen siempre los fixtures y salidas de los tests."""
    return json.loads(Path(path).read_text(encoding="utf-8"))


def fake_bin(folder: Path, name: str, body: str = "") -> Path:
    """Crea un ejecutable falso. Si body está vacío, no hace nada.

    En POSIX: script con shebang y permiso de ejecución, como siempre.
    En Windows no hay shebang y shutil.which solo reconoce extensiones de PATHEXT,
    así que se crean dos ficheros: `name.py` con el cuerpo de verdad (lo lanza
    `win_agent_run` con `sys.executable`, sin pasar por cmd.exe) y `name.cmd` como
    simple marcador para la detección. Si ese .cmd se ejecuta sin el adaptador,
    falla con un error en vez de fingir que el agente funciona.
    """
    body = body or "pass\n"
    if IS_WINDOWS:
        py = folder / f"{name}.py"
        py.write_text(body, encoding="utf-8")
        (folder / f"{name}.cmd").write_text(
            "@echo off\r\n"
            "echo %~n0: agente falso; ejecutalo con el adaptador de los tests, no con cmd.exe>&2\r\n"
            "exit /b 1\r\n", encoding="utf-8")
        return py
    p = folder / name
    p.write_text(f"#!{sys.executable}\n" + body, encoding="utf-8")
    p.chmod(p.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    return p


def win_agent_run(cmd, path, **kwargs):
    """Lanza un agente falso en Windows sin usar cmd.exe (run_main lo parchea en su sitio).

    Los .cmd falsos solo existen para la detección (PATHEXT). Ejecutarlos por cmd.exe
    no sería equivalente a un ejecutable nativo: cmd.exe limita la línea de comandos a
    ~8191 caracteres y reinterpreta comillas, saltos de línea y metacaracteres (`&`,
    `|`, `^`, `%`) de los prompts. En su lugar se lanza el `name.py` homónimo con
    `sys.executable` y `-X utf8`, conservando cwd, env, timeout, stdin, input, stdout
    y stderr del llamador. Si `cmd[0]` no es un .cmd falso dentro de `path`, se falla
    el test: aquí no se debe invocar nunca una CLI real.
    """
    exe = Path(cmd[0])
    folder = os.path.normcase(os.path.abspath(str(path)))
    script = Path(folder) / (exe.stem + ".py")
    if (exe.suffix.lower() != ".cmd"
            or os.path.normcase(os.path.abspath(str(exe.parent))) != folder
            or not script.exists()):
        raise AssertionError(f"El test intenta ejecutar un ejecutable que no es un agente falso: {cmd[0]}")
    if kwargs.get("text"):
        kwargs = {**kwargs, "encoding": "utf-8"}  # transporte UTF-8 del texto sintético
    return _REAL_SUBPROCESS_RUN([sys.executable, "-X", "utf8", str(script), *cmd[1:]], **kwargs)


def run_main(args, path, tty=False, answers=()):
    """Lanza rebo.main con PATH/PATHEXT aislados a `path` y stdout capturado."""
    out = io.StringIO()
    env = {**os.environ, "PATH": str(path), "REBO_HUMOR_SRC": str(EXAMPLE_HUMOR)}
    if IS_WINDOWS:
        env["PATHEXT"] = FAKE_PATHEXT  # aislamiento: no depender del PATHEXT de la máquina
    patches = [mock.patch.dict(os.environ, env, clear=True),
               mock.patch.object(sys.stdin, "isatty", return_value=tty),
               mock.patch("builtins.input", side_effect=list(answers)),
               mock.patch.object(launcher, "open_file", return_value=False),
               contextlib.redirect_stdout(out)]
    if IS_WINDOWS:
        patches.append(mock.patch.object(subprocess, "run",
                                         new=lambda cmd, **kw: win_agent_run(cmd, path, **kw)))
    with contextlib.ExitStack() as stack:
        for patcher in patches:
            stack.enter_context(patcher)
        try:
            code = launcher.main(args)
        except SystemExit as e:
            code = e.code if isinstance(e.code, int) else (print(e.code, file=out) or 1)
    return code, out.getvalue()
