#!/usr/bin/env python3
"""Rebobinado: el año de tu grupo de chat, con humor.

Subcomandos (todos en local, solo biblioteca estándar de Python 3.9+):

  prepare CHAT  Lee el chat (.zip o .txt), calcula estadísticas y prepara la muestra.
                Escribe en --out: stats.json y muestra.txt.
  stats CHAT    Solo estadísticas (stats.json) y resumen en pantalla.
  sample CHAT   Solo la muestra de mensajes (muestra.txt).
  validate      Comprueba humor.json contra stats.json.
  build         Genera la página HTML a partir de stats.json (+ humor.json si existe).

Ejemplo:
  python3 rebobinado.py prepare chat.zip --out salida/
  # … el agente escribe salida/humor.json …
  python3 rebobinado.py build --out salida/
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from rebo import humor as humor_mod  # noqa: E402
from rebo.contacts import load_chat, parse_alias, unnamed_notice  # noqa: E402
from rebo.render import DEFAULT_CREDIT_URL, build_html  # noqa: E402
from rebo.sample import build_sample  # noqa: E402
from rebo.stats import compute, summary_text, write_json  # noqa: E402


def _merge_arg(values: list[str] | None) -> dict[str, str]:
    out = {}
    for v in values or []:
        if "=" not in v:
            raise SystemExit(f"--merge espera «Nombre en el chat=Nombre final», no {v!r}")
        a, b = v.split("=", 1)
        out[a.strip()] = b.strip()
    return out


def _load(args):
    chat, year, contacts = load_chat(args.chat, merge=_merge_arg(args.merge), names=parse_alias(args.alias),
                                     exclude=args.exclude, year=args.year)
    args.contacts = contacts
    return chat, year


def _out(args) -> Path:
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    return out


def _write_json(path: Path, data) -> None:
    write_json(path, data)


def cmd_stats(args, quiet=False):
    chat, year = _load(args)
    stats = compute(chat, year)
    out = _out(args)
    _write_json(out / "stats.json", stats)
    if not quiet:
        print(summary_text(stats))
        notice = unnamed_notice(args.contacts)
        if notice:
            print(notice)
        print(f"→ {out / 'stats.json'}")
    return chat, stats


def cmd_sample(args, chat=None, year=None):
    if chat is None:
        chat, year = _load(args)
    text = build_sample(chat, year, budget=args.budget, max_len=args.max_len)
    out = _out(args)
    (out / "muestra.txt").write_text(text, encoding="utf-8")
    n = sum(1 for line in text.splitlines() if line.startswith("["))
    print(f"Muestra: {n} mensajes, {len(text)} caracteres → {out / 'muestra.txt'}")
    return text


def cmd_prepare(args):
    chat, stats = cmd_stats(args)
    cmd_sample(args, chat, stats["year"])


def _read_humor(out: Path, path: str | None):
    p = Path(path) if path else out / "humor.json"
    if not p.exists():
        return None, p
    try:
        return json.loads(p.read_text(encoding="utf-8")), p
    except json.JSONDecodeError as e:
        raise SystemExit(f"{p} no es JSON válido: {e}")


def cmd_validate(args) -> int:
    out = Path(args.out)
    stats = json.loads((out / "stats.json").read_text(encoding="utf-8"))
    humor, p = _read_humor(out, args.humor)
    if humor is None:
        print(f"No existe {p}.")
        return 1
    try:
        warnings = humor_mod.validate(humor, stats)
    except humor_mod.HumorError as e:
        print("ERRORES en humor.json:")
        for err in e.errors:
            print("  ✗", err)
        return 1
    for w in warnings:
        print("  ! ", w)
    print("humor.json es válido.")
    return 0


def _load_logo(path: str) -> str:
    svg = Path(path).read_text(encoding="utf-8")
    low = svg.lower()
    if "<svg" not in low or "<script" in low:
        raise SystemExit(f"--logo: {path} debe ser un SVG limpio (sin <script>)")
    return svg


def cmd_build(args) -> int:
    out = Path(args.out)
    stats = json.loads((out / "stats.json").read_text(encoding="utf-8"))
    humor, p = _read_humor(out, args.humor)
    if humor is None:
        print(f"Aviso: no hay {p}; la página llevará solo textos automáticos.")
    else:
        try:
            for w in humor_mod.validate(humor, stats):
                print("  ! ", w)
        except humor_mod.HumorError as e:
            print("No genero la página: humor.json tiene errores.")
            for err in e.errors:
                print("  ✗", err)
            return 1
    url = args.credit_url or os.environ.get("REBOBINADO_URL") or DEFAULT_CREDIT_URL
    logo = _load_logo(args.logo) if args.logo else None
    page = build_html(stats, humor, credit_url=url, logo_svg=logo)
    target = Path(args.html) if args.html else out / f"rebobinado-{stats['year']}.html"
    target.write_text(page, encoding="utf-8")
    print(f"Página generada ({len(page) // 1024} KB) → {target}")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="rebobinado", description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)

    def chat_args(p):
        p.add_argument("chat", help="ruta al .zip o .txt exportado de WhatsApp")
        p.add_argument("--year", type=int, help="año a analizar (por defecto, el del último mensaje)")
        p.add_argument("--merge", action="append", metavar="ORIGEN=DESTINO",
                       help="unir dos nombres en uno. Repetible")
        p.add_argument("--alias", action="append", metavar="'Contacto 1=Nombre'",
                       help="poner nombre a un contacto sin nombre (el chat trae su número). Repetible")
        p.add_argument("--exclude", action="append", metavar="NOMBRE", help="dejar fuera a alguien. Repetible")

    def out_arg(p):
        p.add_argument("--out", default="salida", help="carpeta de trabajo (por defecto: ./salida)")

    def sample_args(p):
        p.add_argument("--budget", type=int, default=60_000, help="máximo de caracteres de la muestra (60000)")
        p.add_argument("--max-len", type=int, default=280, help="recorte de cada mensaje (280)")

    p = sub.add_parser("prepare", help="estadísticas + muestra")
    chat_args(p); out_arg(p); sample_args(p)
    p = sub.add_parser("stats", help="solo estadísticas")
    chat_args(p); out_arg(p)
    p = sub.add_parser("sample", help="solo la muestra de mensajes")
    chat_args(p); out_arg(p); sample_args(p)
    for name in ("validate", "build"):
        p = sub.add_parser(name)
        out_arg(p)
        p.add_argument("--humor", help="ruta a humor.json (por defecto, OUT/humor.json)")
        if name == "build":
            p.add_argument("--html", help="fichero HTML de salida (por defecto, OUT/rebobinado-AÑO.html)")
            p.add_argument("--credit-url", help=f"URL del pie «Hecho con Rebobinado» (por defecto {DEFAULT_CREDIT_URL}"
                                                " o la variable REBOBINADO_URL)")
            p.add_argument("--logo", help="fichero SVG con el logo para el pie (sustituye al isotipo de marca)")
    args = ap.parse_args(argv)
    try:
        if args.cmd == "prepare":
            cmd_prepare(args)
        elif args.cmd == "stats":
            cmd_stats(args)
        elif args.cmd == "sample":
            cmd_sample(args)
        elif args.cmd == "validate":
            return cmd_validate(args)
        elif args.cmd == "build":
            return cmd_build(args)
    except (FileNotFoundError, ValueError) as e:
        print(f"Error: {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
