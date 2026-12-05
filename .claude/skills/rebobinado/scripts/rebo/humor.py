"""El JSON de humor que escribe el agente: validación y textos de respaldo.

El esquema formal está en ../../esquema-humor.json. Aquí se valida a mano para no
depender de paquetes externos. Los errores impiden generar la página; los avisos
no (por ejemplo, un texto demasiado largo que quizá no quepa en la tarjeta).
"""
from __future__ import annotations

import re
from datetime import date

VERSION = 1

# campo -> longitud máxima recomendada (caracteres). Por encima, aviso.
LIMITS = {
    "title": 40, "tagline": 120, "total_comment": 160, "closing": 60,
    "theme.title": 32, "theme.text": 200, "topic": 60,
    "big_day.title": 48, "big_day.text": 220, "quote.text": 140, "quote.author": 40,
    "award.title": 48, "award.winner": 40, "award.reason": 120,
    "display_name": 24, "character": 60, "topics": 160, "quote": 140,
    "status_with": 40, "status": 60, "highlight": 120,
}
COUNTS = {"topics": (0, 6), "big_days": (0, 3), "quotes": (0, 4), "awards": (0, 8), "highlights": (0, 4)}


class HumorError(ValueError):
    def __init__(self, errors: list[str]):
        super().__init__("\n".join(errors))
        self.errors = errors


def _str(v) -> bool:
    return isinstance(v, str) and v.strip() != ""


def validate(humor: dict, stats: dict) -> list[str]:
    """Lanza HumorError si hay errores. Devuelve la lista de avisos."""
    errors: list[str] = []
    warnings: list[str] = []
    names = {p["name"] for p in stats["persons"]}

    def length(value, key, where):
        if isinstance(value, str) and len(value) > LIMITS[key]:
            warnings.append(f"{where}: {len(value)} caracteres (recomendado ≤ {LIMITS[key]}); puede no caber.")

    def opt_str(obj, key, where, limit_key=None):
        if key in obj and obj[key] is not None:
            if not isinstance(obj[key], str):
                errors.append(f"{where}.{key} debe ser texto.")
            else:
                length(obj[key], limit_key or key, f"{where}.{key}")

    def count(lst, key, where):
        lo, hi = COUNTS[key]
        if not isinstance(lst, list):
            errors.append(f"{where} debe ser una lista.")
            return False
        if not lo <= len(lst) <= hi:
            warnings.append(f"{where}: {len(lst)} elementos (se usarán como máximo {hi}).")
        return True

    if not isinstance(humor, dict):
        raise HumorError(["El JSON de humor debe ser un objeto."])
    if humor.get("version") != VERSION:
        errors.append(f"«version» debe ser {VERSION}.")
    if humor.get("lang", "es") not in ("es", "en"):
        errors.append("«lang» debe ser \"es\" o \"en\".")

    g = humor.get("group")
    if not isinstance(g, dict):
        errors.append("Falta el objeto «group».")
        g = {}
    if not _str(g.get("title")):
        errors.append("group.title es obligatorio (nombre del grupo para la portada).")
    for k in ("title", "tagline", "total_comment", "closing"):
        opt_str(g, k, "group")
    if "theme" in g:
        th = g["theme"]
        if not isinstance(th, dict) or not _str(th.get("title")):
            errors.append("group.theme necesita «title» (y opcionalmente «text»).")
        else:
            opt_str(th, "title", "group.theme", "theme.title")
            opt_str(th, "text", "group.theme", "theme.text")
    if "topics" in g and count(g["topics"], "topics", "group.topics"):
        for i, t in enumerate(g["topics"]):
            if not _str(t):
                errors.append(f"group.topics[{i}] debe ser texto.")
            else:
                length(t, "topic", f"group.topics[{i}]")
    if "big_days" in g and count(g["big_days"], "big_days", "group.big_days"):
        for i, d in enumerate(g["big_days"]):
            w = f"group.big_days[{i}]"
            if not isinstance(d, dict) or not _str(d.get("date")) or not _str(d.get("title")):
                errors.append(f"{w} necesita «date» (AAAA-MM-DD) y «title».")
                continue
            try:
                date.fromisoformat(d["date"])
            except ValueError:
                errors.append(f"{w}.date no es una fecha AAAA-MM-DD: {d['date']!r}.")
                continue
            if d["date"] not in stats["by_day"]:
                errors.append(f"{w}.date: no hubo mensajes el {d['date']}.")
            opt_str(d, "title", w, "big_day.title")
            opt_str(d, "text", w, "big_day.text")
    if "quotes" in g and count(g["quotes"], "quotes", "group.quotes"):
        for i, q in enumerate(g["quotes"]):
            w = f"group.quotes[{i}]"
            if not isinstance(q, dict) or not _str(q.get("text")):
                errors.append(f"{w} necesita «text».")
                continue
            opt_str(q, "text", w, "quote.text")
            opt_str(q, "author", w, "quote.author")
    if "awards" in g and count(g["awards"], "awards", "group.awards"):
        for i, a in enumerate(g["awards"]):
            w = f"group.awards[{i}]"
            if not isinstance(a, dict) or not _str(a.get("title")) or not _str(a.get("winner")):
                errors.append(f"{w} necesita «title» y «winner».")
                continue
            for k in ("title", "winner", "reason"):
                opt_str(a, k, w, f"award.{k}")

    people = humor.get("people", [])
    if not isinstance(people, list):
        errors.append("«people» debe ser una lista.")
        people = []
    seen = set()
    for i, p in enumerate(people):
        w = f"people[{i}]"
        if not isinstance(p, dict):
            errors.append(f"{w} debe ser un objeto.")
            continue
        a = p.get("author")
        if a not in names:
            errors.append(f"{w}.author {a!r} no está en las estadísticas. Usa el nombre exacto de stats.json.")
        elif a in seen:
            errors.append(f"{w}.author {a!r} está repetido.")
        seen.add(a)
        if not p.get("hidden") and not _str(p.get("character")):
            errors.append(f"{w}.character es obligatorio (el personaje de esa persona).")
        for k in ("display_name", "character", "topics", "quote", "status_with", "status"):
            opt_str(p, k, w)
        if "highlights" in p and count(p["highlights"], "highlights", f"{w}.highlights"):
            for j, h in enumerate(p["highlights"]):
                if not _str(h):
                    errors.append(f"{w}.highlights[{j}] debe ser texto.")
                else:
                    length(h, "highlight", f"{w}.highlights[{j}]")
        if "award" in p:
            aw = p["award"]
            if not isinstance(aw, dict) or not _str(aw.get("title")):
                errors.append(f"{w}.award necesita «title».")
            else:
                opt_str(aw, "title", f"{w}.award", "award.title")
                opt_str(aw, "reason", f"{w}.award", "award.reason")
        if "hidden" in p and not isinstance(p["hidden"], bool):
            errors.append(f"{w}.hidden debe ser true o false.")
    missing = names - seen
    if missing:
        warnings.append("Sin humor (se usarán textos automáticos): " + ", ".join(sorted(missing)) + ".")

    if errors:
        raise HumorError(errors)
    return warnings


# ---------------------------------------------------------------- respaldo

AUTO = {
    "es": {
        "most_messages": ("El motor del grupo", "Si el chat late, es por ti."),
        "early_bird": ("Quien abre el día", "Fuiste el primer mensaje del día más veces que nadie."),
        "night_owl": ("El búho", "Tus mejores ideas llegan pasada la medianoche."),
        "laughs": ("La risa fácil", "Nadie se ríe tanto (ni tan alto)."),
        "media": ("Corresponsal gráfico", "Fotos, vídeos, audios: tú lo documentas todo."),
        "longest_messages": ("El de los párrafos", "Tus mensajes vienen con índice."),
        "shortest_messages": ("Telegrama humano", "Pocas palabras, todas necesarias."),
        "questions": ("El de las preguntas", "Siempre hay algo que aclarar."),
        "default": ("Presencia constante", "Siempre por ahí, aportando a su manera."),
        "quiet": ("Edición limitada", "Escribe poco, pero cuando escribe se nota."),
    },
    "en": {
        "most_messages": ("The group's engine", "If the chat has a pulse, it's you."),
        "early_bird": ("The day opener", "First message of the day more often than anyone."),
        "night_owl": ("The night owl", "Your best ideas arrive after midnight."),
        "laughs": ("Easy laugher", "Nobody laughs this much (or this loud)."),
        "media": ("Chief photographer", "Photos, videos, voice notes: you document it all."),
        "longest_messages": ("The essayist", "Your messages come with a table of contents."),
        "shortest_messages": ("Human telegram", "Few words, all of them necessary."),
        "questions": ("The curious one", "There's always something to clarify."),
        "default": ("Steady presence", "Always around, contributing in their own way."),
        "quiet": ("Limited edition", "Rarely writes, but it counts when they do."),
    },
}


def auto_person(p: dict, stats: dict, lang: str = "es") -> dict:
    """Texto automático (sin leer mensajes) para quien no tenga humor escrito."""
    texts = AUTO[lang]
    key = "default"
    for r in stats.get("records", []):
        if r["winner"] == p["name"] and r["id"] in texts:
            key = r["id"]
            break
    else:
        if p["share"] < 3:
            key = "quiet"
    title, reason = texts[key]
    words = ", ".join(w for w, _ in (p.get("distinct_words") or p.get("top_words") or [])[:3])
    return {
        "author": p["name"],
        "character": title,
        "topics": (("Palabras que más usas: " if lang == "es" else "Your words: ") + words) if words else None,
        "award": {"title": title, "reason": reason},
        "_auto": True,
    }


def auto_group(stats: dict, lang: str = "es") -> dict:
    name = stats.get("chat_name") or ("El grupo" if lang == "es" else "The group")
    return {"title": name}


def merge_defaults(humor: dict | None, stats: dict) -> dict:
    """Devuelve un humor completo: lo escrito por el agente + respaldo automático."""
    humor = dict(humor or {"version": VERSION, "lang": stats.get("lang", "es")})
    lang = humor.get("lang") or stats.get("lang", "es")
    humor["lang"] = lang
    humor["group"] = {**auto_group(stats, lang), **(humor.get("group") or {})}
    by_author = {p["author"]: p for p in humor.get("people", [])}
    people = []
    for p in stats["persons"]:
        h = by_author.get(p["name"]) or auto_person(p, stats, lang)
        if h.get("hidden"):
            continue
        people.append(h)
    humor["people"] = people
    return humor


def slugify(s: str) -> str:
    from .parser import normalize
    s = re.sub(r"[^a-z0-9]+", "-", normalize(s).replace("ñ", "n")).strip("-")
    return s or "persona"
