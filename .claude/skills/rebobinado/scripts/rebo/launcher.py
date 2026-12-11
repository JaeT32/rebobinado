"""Lanzador local: ./rebobinado CHAT [--agent X] [--yes]

1. Calcula estadísticas y la muestra en local.
2. Detecta los agentes de terminal instalados y deja elegir uno.
3. Avisa de que la muestra pasará por el modelo del agente y pide confirmación.
4. Ejecuta el agente en modo no interactivo con las instrucciones compartidas
   (instrucciones.md, las mismas que usa la skill) para que escriba humor.json.
5. Valida, genera la página y la abre.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import webbrowser
from pathlib import Path

from . import humor as humor_mod
from .agents import AGENTS, ANSWER_FILE, by_id, detect
from .contacts import load_chat, parse_alias, unnamed_notice
from .render import DEFAULT_CREDIT_URL, build_html
from .sample import build_sample
from .stats import compute, summary_text, write_json

SKILL_DIR = Path(__file__).resolve().parents[2]
SCRIPTS = SKILL_DIR / "scripts"
INSTRUCTIONS = SKILL_DIR / "instrucciones.md"

# Consolas Windows (cp1252) no pueden imprimir «→» y friends: no dejar que un print tumbe el lanzador.
for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):
        try:
            _stream.reconfigure(errors="replace")
        except Exception:
            pass

EXPORT_HELP = """\
Rebobinado necesita el chat exportado de WhatsApp (.zip o .txt).

Cómo exportarlo:
  • Android: abre el grupo → ⋮ → Más → Exportar chat → «Sin archivos multimedia».
  • iPhone:  abre el grupo → toca su nombre arriba → Exportar chat → «Sin archivos multimedia».
Guárdalo o envíatelo al ordenador y luego:

  ./rebobinado "Chat de WhatsApp con Mi grupo.zip"

Opciones: --agent claude|codex|opencode|agy|copilot  --yes  --year 2025  --out carpeta
Más ayuda: ./rebobinado --help
"""


def build_prompt(workdir: Path, fix_errors: list[str] | None = None, inline: bool = False) -> str:
    """Prompt común: cabecera del lanzador + instrucciones.md (las mismas que la skill).

    En modo «inline» el agente no lee ni escribe ficheros: el contenido de stats.json y
    muestra.txt va al final del prompt y la respuesta debe ser solo el JSON de humor.json.
    """
    instructions = INSTRUCTIONS.read_text(encoding="utf-8")
    if inline:
        head = [
            "Eres quien escribe los textos con humor de Rebobinado, en modo no interactivo.",
            "En este modo NO usas herramientas ni ficheros: el contenido de stats.json y de",
            "muestra.txt va al final de este mensaje. La persona usuaria ya ha dado permiso para",
            "que lo leas. No hagas preguntas. Sigue las instrucciones de abajo, pero en lugar de",
            "escribir humor.json, RESPONDE ÚNICAMENTE con su contenido: un objeto JSON válido,",
            "sin texto antes ni después y sin bloque de código.",
            "No uses la red ni busques nada en internet: todo lo que necesitas está aquí.",
        ]
        if fix_errors:
            head += ["", "Tu respuesta anterior tenía estos errores; corrígelos:"] + [f"  - {e}" for e in fix_errors]
            prev = workdir / "humor.json"
            if prev.exists():
                head += ["", "Respuesta anterior:", prev.read_text(encoding="utf-8")]
        data = [
            "", "---", "", "# stats.json", "", (workdir / "stats.json").read_text(encoding="utf-8"),
            "", "# muestra.txt", "", (workdir / "muestra.txt").read_text(encoding="utf-8"),
        ]
        return "\n".join(head) + "\n\n---\n\n" + instructions + "\n".join(data)
    head = [
        "Eres quien escribe los textos con humor de Rebobinado, en modo no interactivo.",
        f"Carpeta de trabajo (la actual): {workdir}",
        "Los pasos locales ya están hechos: en esta carpeta están stats.json y muestra.txt.",
        "La persona usuaria ya ha dado permiso para que leas muestra.txt. No hagas preguntas:",
        "nadie va a contestar. Lee solo stats.json y muestra.txt, escribe solo humor.json en",
        "esta carpeta, no uses la red y no ejecutes nada salvo, si puedes, el validador:",
        f"  python3 \"{SCRIPTS / 'rebobinado.py'}\" validate --out .",
        "Cuando humor.json esté escrito, termina con una línea que diga HECHO.",
    ]
    if fix_errors:
        head += ["", "humor.json ya existe pero tiene estos errores. Corrígelos sin cambiar lo que está bien:"]
        head += [f"  - {e}" for e in fix_errors]
    return "\n".join(head) + "\n\n---\n\n" + instructions


# Linux limita cada argumento a 128 KiB (MAX_ARG_STRLEN). Dejamos margen para el reintento,
# que añade la respuesta anterior y los errores.
# Windows (CreateProcess) limita la línea de comandos completa a 32767 unidades UTF-16; los
# bytes UTF-8 nunca son menos que unidades, así que 30000 bytes son un techo conservador.
ARG_LIMIT = 30_000 if os.name == "nt" else 100_000


def fit_sample(chat, year, workdir: Path, budget: int, limit: int = ARG_LIMIT) -> str:
    """Muestra para agentes que reciben el prompt como argumento: recorta el presupuesto
    hasta que el prompt completo quepa en `limit` bytes."""
    for _ in range(6):
        sample = build_sample(chat, year, budget=budget)
        (workdir / "muestra.txt").write_text(sample, encoding="utf-8")
        size = len(build_prompt(workdir, inline=True).encode("utf-8"))
        if size <= limit:
            return sample
        # quitamos lo que sobra (en bytes, que con tildes y emojis son más que caracteres)
        ratio = len(sample) / max(1, len(sample.encode("utf-8")))
        budget = int(min(budget, len(sample)) - (size - limit) * ratio) - 500
        if budget < 2_000:
            break
    raise SystemExit("No consigo que la muestra quepa en el prompt; prueba con --budget más bajo.")


def ask(question: str, default: bool = False) -> bool:
    suffix = " [S/n] " if default else " [s/N] "
    try:
        answer = input(question + suffix).strip().lower()
    except EOFError:
        return default
    if not answer:
        return default
    return answer[0] in "sy"


def choose_agent(installed, wanted: str | None, interactive: bool):
    if wanted:
        agent = by_id(wanted)
        if agent is None:
            raise SystemExit(f"Agente desconocido: {wanted}. Opciones: {', '.join(a.id for a in AGENTS)}.")
        for a, where in installed:
            if a is agent:
                return a, where
        names = ", ".join(a.id for a, _ in installed) or "ninguno"
        raise SystemExit(f"{agent.name} ({agent.binary}) no está instalado. Instalados: {names}.")
    if not installed:
        return None, None
    if len(installed) == 1:
        return installed[0]
    if not interactive:
        names = ", ".join(a.id for a, _ in installed)
        raise SystemExit(f"Hay varios agentes instalados ({names}). Elige uno con --agent.")
    print("\nAgentes instalados:")
    for i, (a, where) in enumerate(installed, 1):
        note = "" if a.tested else "  (sin probar)"
        print(f"  {i}. {a.name} — {where}{note}")
    while True:
        try:
            raw = input(f"¿Cuál uso? [1-{len(installed)}, 1 por defecto] ").strip() or "1"
        except EOFError:
            raw = "1"
        if raw.isdigit() and 1 <= int(raw) <= len(installed):
            return installed[int(raw) - 1]
        agent = by_id(raw)
        for a, where in installed:
            if a is agent:
                return a, where
        print("No te he entendido; escribe el número.")


def extract_json(text: str) -> str | None:
    """Saca el objeto JSON de una respuesta (aunque venga con ```json … ``` o texto alrededor)."""
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end <= start:
        return None
    return text[start:end + 1]


def run_agent(agent, binary: str, workdir: Path, fix_errors=None, timeout: int = 1200) -> int:
    """Ejecuta el agente. Su salida va a agente.log (en modo en línea, incluye la muestra)."""
    prompt = build_prompt(workdir, fix_errors, inline=agent.inline)
    cmd = agent.command(prompt, str(workdir), binary)
    label = "«instrucciones + estadísticas + muestra»" if agent.inline else "«instrucciones»"
    shown = " ".join(c if c != prompt else label for c in cmd)
    log = workdir / "agente.log"
    print(f"\n→ {shown}" + ("  < «instrucciones + estadísticas + muestra»" if agent.inline and agent.stdin_prompt else ""))
    print(f"  Trabajando… puede tardar unos minutos. Registro: {log}")
    env = {**os.environ, **agent.env}
    answer = workdir / ANSWER_FILE
    if agent.inline and answer.exists():
        answer.unlink()
    via_stdin = agent.inline and agent.stdin_prompt
    try:
        with open(log, "a", encoding="utf-8") as fh:
            fh.write(f"\n===== {' '.join(shown.split()[:2])} =====\n")
            fh.flush()
            out = open(answer, "w", encoding="utf-8") if agent.answer_on_stdout else fh
            try:
                # encoding="utf-8": en Windows subprocess usa la codepage del locale (cp1252) para el
                # stdin y el prompt (con «→», acentos…) revienta el hilo de escritura: el agente se queda
                # esperando para siempre hasta el timeout.
                code = subprocess.run(cmd, cwd=workdir, env=env, timeout=timeout, stdout=out,
                                      stderr=subprocess.STDOUT if out is fh else fh,
                                      input=prompt if via_stdin else None,
                                      stdin=None if via_stdin else subprocess.DEVNULL, text=True,
                                      encoding="utf-8").returncode
            finally:
                if out is not fh:
                    out.close()
    except subprocess.TimeoutExpired:
        print(f"El agente no ha terminado en {timeout // 60} minutos.")
        return 124
    if agent.inline and answer.exists():
        text = answer.read_text(encoding="utf-8")
        body = extract_json(text)
        if body:
            (workdir / "humor.json").write_text(body + "\n", encoding="utf-8")
        elif agent.answer_on_stdout and text.strip():
            with open(log, "a", encoding="utf-8") as fh:
                fh.write(text)
    if code != 0 or not (workdir / "humor.json").exists():
        tail = log.read_text(encoding="utf-8", errors="replace").splitlines()[-12:]
        print("  Últimas líneas del registro:\n    " + "\n    ".join(tail))
    return code


def open_file(path: Path) -> bool:
    try:
        return webbrowser.open(path.resolve().as_uri())
    except Exception:
        return False


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(
        prog="rebobinado",
        description="Convierte un chat de grupo exportado de WhatsApp en una página con el año del grupo, con humor.",
        epilog="Agentes: " + ", ".join(f"{a.id} ({a.binary})" for a in AGENTS),
    )
    ap.add_argument("chat", nargs="?", help="el .zip o .txt exportado de WhatsApp")
    ap.add_argument("--agent", help="agente a usar sin preguntar (" + ", ".join(a.id for a in AGENTS) + ")")
    ap.add_argument("--yes", "-y", action="store_true", help="no pedir confirmación antes de enviar la muestra al agente")
    ap.add_argument("--no-agent", action="store_true", help="no usar ningún agente: página solo con estadísticas")
    ap.add_argument("--out", help="carpeta de trabajo (por defecto: ./rebobinado-AÑO)")
    ap.add_argument("--year", type=int, help="año a analizar (por defecto, el del último mensaje)")
    ap.add_argument("--merge", action="append", default=[], metavar="ORIGEN=DESTINO", help="unir dos nombres (repetible)")
    ap.add_argument("--alias", action="append", default=[], metavar="'Contacto 1=Nombre'",
                    help="poner nombre a un contacto sin nombre, que el chat trae como número (repetible)")
    ap.add_argument("--exclude", action="append", default=[], metavar="NOMBRE", help="dejar fuera a alguien (repetible)")
    ap.add_argument("--budget", type=int, default=60_000, help="máximo de caracteres de la muestra (60000)")
    ap.add_argument("--credit-url", help="URL del pie «Hecho con Rebobinado»")
    ap.add_argument("--logo", help="fichero SVG con el logo para el pie (sustituye al isotipo de marca)")
    ap.add_argument("--no-open", action="store_true", help="no abrir la página al terminar")
    ap.add_argument("--list-agents", action="store_true", help="enseñar qué agentes hay instalados y salir")
    args = ap.parse_args(argv)
    interactive = sys.stdin.isatty()

    if args.list_agents:
        installed = {a.id: w for a, w in detect()}
        for a in AGENTS:
            state = installed.get(a.id, "no instalado")
            print(f"{a.id:9} {a.name:13} {state}{'' if a.tested else '  (sin probar)'}")
        return 0

    if not args.chat or not Path(args.chat).is_file():
        if args.chat:
            print(f"No encuentro el fichero: {args.chat}\n")
        print(EXPORT_HELP)
        return 1

    # 1. Local: estadísticas y muestra.
    merge = {}
    for m in args.merge:
        if "=" not in m:
            raise SystemExit(f"--merge espera «Nombre en el chat=Nombre final», no {m!r}")
        a, b = m.split("=", 1)
        merge[a.strip()] = b.strip()
    try:
        chat, year, contacts = load_chat(args.chat, merge=merge, names=parse_alias(args.alias),
                                         exclude=args.exclude, year=args.year)
        stats = compute(chat, year)
    except (ValueError, FileNotFoundError) as e:
        print(f"Error: {e}")
        return 2
    out = Path(args.out or f"rebobinado-{year}").resolve()
    out.mkdir(parents=True, exist_ok=True)
    write_json(out / "stats.json", stats)
    print(summary_text(stats))
    notice = unnamed_notice(contacts, cmd="./rebobinado CHAT --alias")
    if notice:
        print("\n" + notice)

    humor = None
    if not args.no_agent:
        installed = detect()
        agent, binary = choose_agent(installed, args.agent, interactive)
        if agent is None:
            print("\nNo encuentro ningún agente instalado (" + ", ".join(a.binary for a in AGENTS) + ").")
            if not (args.yes or (interactive and ask("¿Genero la página solo con estadísticas, sin humor?", True))):
                return 1
        else:
            if agent.inline and not agent.stdin_prompt:
                sample = fit_sample(chat, year, out, args.budget)
            else:
                sample = build_sample(chat, year, budget=args.budget)
                (out / "muestra.txt").write_text(sample, encoding="utf-8")
            n = sum(1 for line in sample.splitlines() if line.startswith("["))
            print(f"\nUsaré {agent.name}{'' if agent.tested else ' (integración sin probar)'}.")
            print(f"Permisos: {agent.permissions}.")
            print(f"AVISO: una muestra de {n} mensajes ({len(sample):,} caracteres, sin teléfonos, correos ni enlaces)"
                  f"\nse enviará al modelo de IA que use {agent.name}. El resto del chat no sale de tu ordenador."
                  f"\nPuedes revisarla antes en: {out / 'muestra.txt'}")
            if not args.yes:
                if not interactive:
                    print("Sin terminal interactiva: añade --yes para confirmar.")
                    return 1
                if not ask("¿Continuar?"):
                    print("Cancelado. No se ha enviado nada.")
                    return 1
            humor_path = out / "humor.json"
            errors = None
            for attempt in range(3):
                code = run_agent(agent, binary, out, errors)
                if not humor_path.exists():
                    print(f"\n{agent.name} ha terminado (código {code}) sin escribir humor.json.")
                    break
                try:
                    humor = json.loads(humor_path.read_text(encoding="utf-8"))
                    for w in humor_mod.validate(humor, stats):
                        print("  ! ", w)
                    break
                except json.JSONDecodeError as e:
                    errors = [f"humor.json no es JSON válido: {e}"]
                except humor_mod.HumorError as e:
                    errors = e.errors
                humor = None
                print("\nhumor.json tiene errores:" + "".join(f"\n  ✗ {x}" for x in errors))
                if attempt < 2:
                    print("Le pido al agente que los corrija…")
            if humor is None:
                print("Genero la página con textos automáticos (sin humor del agente).")

    # 5. Página.
    url = args.credit_url or os.environ.get("REBOBINADO_URL") or DEFAULT_CREDIT_URL
    logo = None
    if args.logo:
        logo = Path(args.logo).read_text(encoding="utf-8")
        if "<svg" not in logo.lower() or "<script" in logo.lower():
            raise SystemExit(f"--logo: {args.logo} debe ser un SVG limpio (sin <script>)")
    page = out / f"rebobinado-{year}.html"
    page.write_text(build_html(stats, humor, credit_url=url, logo_svg=logo), encoding="utf-8")
    print(f"\nListo: {page}")
    if not args.no_open and open_file(page):
        print("(abierta en el navegador)")
    print("La página contiene frases del grupo: compártela solo con el grupo. Puedes borrar"
          f"\nstats.json y muestra.txt de {out} cuando acabes.")
    return 0
