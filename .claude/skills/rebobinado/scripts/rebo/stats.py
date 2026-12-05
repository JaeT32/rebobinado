"""Estadísticas del año a partir de un Chat ya leído. Todo se calcula en local."""
from __future__ import annotations

import re
from collections import Counter, defaultdict
from datetime import date, timedelta

from .parser import Chat, Message, normalize

SCHEMA = "rebobinado-stats/1"

EMOJI = re.compile(
    "(?:[\U0001F1E6-\U0001F1FF]{2})"  # banderas
    "|(?:[\U0001F300-\U0001F3FA\U0001F400-\U0001FAFF☀-➿⭐⭕⌚⌛⏩-⏺]"
    "️?[\U0001F3FB-\U0001F3FF]?"
    "(?:‍[\U0001F300-\U0001FAFF☀-➿]️?[\U0001F3FB-\U0001F3FF]?)*)"
)
LAUGH = re.compile(
    r"(?<![a-zñ])(?:j[aeiosj]*j[aeiosj]*|(?:ha){2,}h?|(?:he){2,}h?|xd+|lol|lmao)(?![a-zñ])",
    re.IGNORECASE,
)
LAUGH_EMOJI = re.compile("[\U0001F602\U0001F923\U0001F606\U0001F639]")
URL = re.compile(r"https?://\S+|www\.\S+", re.IGNORECASE)
WORD = re.compile(r"[a-zñ]{4,}")

# Palabras vacías (español e inglés) que no dicen nada del grupo.
STOP = set(normalize(w) for w in """
para pero como porque cuando donde quien desde hasta sobre entre durante tambien todavia
esto esta este estos estas eso esos esas aquel aquella algo algun alguna algunos nada nadie
todo toda todos todas otro otra otros otras mismo misma cada cual poco poca mucho mucha
muchos muchas tanto tanta menos mejor peor bien bueno buena buenos vale pues luego ahora
entonces aqui alli ahi asi solo tengo tienes tiene tenemos teneis tienen tenia habia hemos
habeis haya estoy estas estamos estais estan estaba estar sera seria somos sois eran fueron
hacer hace hago haces hacemos haceis hacen hecho decir dice digo dices dicho creo crees
saber sabe sabes vamos vais voy van vaya venga vengo viene ver veo verdad igual nunca
siempre mañana tarde noche hola adios gracias porfa favor jaja jajaja jajajaja jeje
mensaje eliminado omitido multimedia archivo adjunto editado imagen audio video sticker
https http www com that this with have from they what your just about will would there
their which when were been them then than some like know dont cant yeah okay hahaha
image omitted media deleted message edited
alguien quiere quieres visto casi dejo deje llevo pasa paso hora horas cosa cosas
""".split())

WEEKDAYS = 7
LANG_HINTS = {
    "es": set("que de la el y no en los es lo pero por un una se me te ya si mas muy esta".split()),
    "en": set("the and you to is it of that in i was for on are this but have just with".split()),
}


def guess_lang(texts) -> str:
    """«es» o «en» según las palabras más comunes (por defecto, es)."""
    counts = {k: 0 for k in LANG_HINTS}
    for t in texts:
        for w in re.findall(r"[a-zñ]+", normalize(t)):
            for k, hints in LANG_HINTS.items():
                counts[k] += w in hints
    return "en" if counts["en"] > counts["es"] else "es"


def _laughs(text: str) -> bool:
    return bool(LAUGH.search(text) or LAUGH_EMOJI.search(text))


def _streaks(days: list[date]) -> tuple[int, int]:
    """(racha más larga de días seguidos con mensajes, silencio más largo en días)."""
    if not days:
        return 0, 0
    best = cur = 1
    gap = 0
    for a, b in zip(days, days[1:]):
        diff = (b - a).days
        if diff == 1:
            cur += 1
            best = max(best, cur)
        else:
            cur = 1
            gap = max(gap, diff - 1)
    return best, gap


def available_years(chat: Chat) -> Counter:
    return Counter(m.dt.year for m in chat.messages if m.author)


def default_year(chat: Chat) -> int:
    years = available_years(chat)
    if not years:
        raise ValueError("El chat no tiene mensajes de personas.")
    return max(years)


def compute(chat: Chat, year: int | None = None, top_n_days: int = 8) -> dict:
    year = year or default_year(chat)
    msgs: list[Message] = [m for m in chat.messages if m.author and m.dt.year == year]
    if not msgs:
        years = ", ".join(str(y) for y in sorted(available_years(chat)))
        raise ValueError(f"No hay mensajes en {year}. Años con mensajes: {years or 'ninguno'}.")
    msgs.sort(key=lambda m: m.dt)

    by_month = [0] * 12
    by_hour = [0] * 24
    by_weekday = [0] * WEEKDAYS
    by_day: Counter = Counter()
    kinds: Counter = Counter()
    words_all: Counter = Counter()
    emojis_all: Counter = Counter()
    day_authors: dict[str, Counter] = defaultdict(Counter)
    first_of_day: dict[str, str] = {}
    laughs_total = 0

    P = defaultdict(lambda: {
        "n": 0, "kinds": Counter(), "hours": Counter(), "weekdays": Counter(), "days": set(),
        "words": Counter(), "emojis": Counter(), "chars": 0, "texts": 0, "laughs": 0,
        "links": 0, "questions": 0, "shouts": 0, "first_of_day": 0, "night": 0, "early": 0,
        "edited": 0, "longest": 0, "months": Counter(),
    })

    for m in msgs:
        p = P[m.author]
        day = m.dt.date().isoformat()
        p["n"] += 1
        p["kinds"][m.kind] += 1
        p["hours"][m.dt.hour] += 1
        p["weekdays"][m.dt.weekday()] += 1
        p["months"][m.dt.month] += 1
        p["days"].add(day)
        p["edited"] += m.edited
        by_month[m.dt.month - 1] += 1
        by_hour[m.dt.hour] += 1
        by_weekday[m.dt.weekday()] += 1
        by_day[day] += 1
        kinds[m.kind] += 1
        day_authors[day][m.author] += 1
        if day not in first_of_day:
            first_of_day[day] = m.author
            p["first_of_day"] += 1
        if m.dt.hour < 6:
            p["night"] += 1
        elif m.dt.hour < 8:
            p["early"] += 1
        if m.kind != "text":
            continue
        t = m.text
        p["texts"] += 1
        p["chars"] += len(t)
        p["longest"] = max(p["longest"], len(t))
        if _laughs(t):
            p["laughs"] += 1
            laughs_total += 1
        if URL.search(t):
            p["links"] += 1
        if "?" in t:
            p["questions"] += 1
        letters = [c for c in t if c.isalpha()]
        if len(letters) >= 6 and all(c.isupper() for c in letters):
            p["shouts"] += 1
        for e in EMOJI.findall(t):
            e = e.replace("️", "")
            p["emojis"][e] += 1
            emojis_all[e] += 1
        for w in WORD.findall(normalize(URL.sub(" ", t))):
            if w not in STOP and not LAUGH.fullmatch(w):
                p["words"][w] += 1
                words_all[w] += 1

    days_sorted = sorted(date.fromisoformat(d) for d in by_day)
    streak, silence = _streaks(days_sorted)
    total = len(msgs)
    span_days = (date(year, 12, 31) - date(year, 1, 1)).days + 1
    if msgs[-1].dt.year == year and msgs[-1].dt.date() < date(year, 12, 31):
        span_days = (msgs[-1].dt.date() - date(year, 1, 1)).days + 1

    persons = []
    for author, p in sorted(P.items(), key=lambda x: (-x[1]["n"], x[0])):
        tot_w = sum(p["words"].values()) or 1
        others = words_all.copy()
        others.subtract(p["words"])
        other_tot = sum(v for v in others.values() if v > 0) or 1
        distinct = sorted(
            ((c / tot_w) / ((max(others[w], 0) + 1) / other_tot), w, c)
            for w, c in p["words"].items() if c >= 3
        )[::-1][:12]
        media = sum(v for k, v in p["kinds"].items() if k not in ("text", "deleted", "poll", "location"))
        persons.append({
            "name": author,
            "messages": p["n"],
            "share": round(100 * p["n"] / total, 1),
            "active_days": len(p["days"]),
            "kinds": dict(p["kinds"]),
            "media": media,
            "deleted": p["kinds"].get("deleted", 0),
            "edited": p["edited"],
            "laughs": p["laughs"],
            "laugh_rate": round(100 * p["laughs"] / max(1, p["texts"]), 1),
            "links": p["links"],
            "questions": p["questions"],
            "shouts": p["shouts"],
            "avg_length": round(p["chars"] / max(1, p["texts"]), 1),
            "longest_message": p["longest"],
            "peak_hour": p["hours"].most_common(1)[0][0],
            "favorite_weekday": p["weekdays"].most_common(1)[0][0],
            "best_month": p["months"].most_common(1)[0][0],
            "by_hour": [p["hours"].get(h, 0) for h in range(24)],
            "first_of_day": p["first_of_day"],
            "night": p["night"],
            "early": p["early"],
            "top_emojis": p["emojis"].most_common(5),
            "top_words": p["words"].most_common(15),
            "distinct_words": [(w, c) for _, w, c in distinct],
        })
    for i, p in enumerate(persons, 1):
        p["rank"] = i

    top_days = []
    for d, n in sorted(by_day.items(), key=lambda x: (-x[1], x[0]))[:top_n_days]:
        top_days.append({"date": d, "messages": n,
                         "top_authors": [a for a, _ in day_authors[d].most_common(3)]})

    media_total = sum(v for k, v in kinds.items() if k not in ("text", "deleted", "poll", "location"))
    stats = {
        "schema": SCHEMA,
        "year": year,
        "chat_name": chat.name,
        "lang": guess_lang(m.text for m in msgs if m.kind == "text"),
        "date_order": chat.date_order,
        "first": msgs[0].dt.isoformat(timespec="minutes"),
        "last": msgs[-1].dt.isoformat(timespec="minutes"),
        "total": total,
        "people": len(persons),
        "active_days": len(by_day),
        "per_day": round(total / span_days, 1),
        "longest_streak": streak,
        "longest_silence": silence,
        "by_month": by_month,
        "by_hour": by_hour,
        "by_weekday": by_weekday,
        "by_day": dict(sorted(by_day.items())),
        "top_days": top_days,
        "kinds": dict(kinds),
        "media": media_total,
        "deleted": kinds.get("deleted", 0),
        "laughs": laughs_total,
        "night": sum(by_hour[:6]),
        "top_emojis": emojis_all.most_common(15),
        "top_words": words_all.most_common(60),
        "persons": persons,
    }
    stats["records"] = records(stats)
    return stats


def records(stats: dict) -> list[dict]:
    """Premios automáticos basados solo en números (el agente puede reutilizarlos o no)."""
    ps = stats["persons"]
    if not ps:
        return []
    out = []

    def best(key, label, unit, min_value=1, reverse=True, pool=None):
        pool = pool or ps
        cand = sorted(pool, key=lambda p: p[key], reverse=reverse)
        if cand and (cand[0][key] >= min_value if reverse else True):
            out.append({"id": label, "winner": cand[0]["name"], "value": cand[0][key], "unit": unit})

    best("messages", "most_messages", "messages")
    best("first_of_day", "early_bird", "days")
    best("night", "night_owl", "messages")
    best("laughs", "laughs", "messages")
    best("media", "media", "files")
    best("deleted", "deleted", "messages")
    regulars = [p for p in ps if p["messages"] >= max(5, stats["total"] * 0.02)] or ps
    best("avg_length", "longest_messages", "chars", pool=regulars)
    best("avg_length", "shortest_messages", "chars", reverse=False, pool=regulars)
    best("questions", "questions", "messages")
    best("shouts", "shouts", "messages")
    best("links", "links", "links")
    return out


def write_json(path, data) -> None:
    """JSON legible pero compacto: las listas sin objetos dentro van en una sola línea."""
    import json
    from pathlib import Path
    text = json.dumps(data, ensure_ascii=False, indent=1)
    text = re.sub(r"\[\s*([^\[\]{}]*?)\s*\]", lambda m: "[" + re.sub(r"\s*\n\s*", " ", m.group(1)) + "]", text)
    Path(path).write_text(text + "\n", encoding="utf-8")


def summary_text(stats: dict) -> str:
    """Resumen corto para mostrar en la terminal."""
    lines = [
        f"Año {stats['year']}: {stats['total']} mensajes de {stats['people']} personas "
        f"({stats['per_day']} al día, {stats['active_days']} días con actividad).",
        "Personas (mensajes):",
    ]
    for p in stats["persons"]:
        lines.append(f"  {p['rank']:>2}. {p['name']} — {p['messages']}")
    d = stats["top_days"][0] if stats["top_days"] else None
    if d:
        lines.append(f"Día más movido: {d['date']} ({d['messages']} mensajes).")
    return "\n".join(lines)
