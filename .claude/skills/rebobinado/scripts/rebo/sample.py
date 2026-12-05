"""Muestra representativa de mensajes para que el agente escriba el humor.

Solo esta muestra sale del ordenador (hacia el modelo del agente). Por eso:
- tiene un tope de caracteres (por defecto 60 000, unas 15-20k palabras);
- se quitan teléfonos, correos y enlaces;
- no incluye multimedia, mensajes borrados ni avisos del sistema;
- cada mensaje se recorta a una longitud máxima.

Reparto del presupuesto:
1. Los días más movidos (con su contexto), porque ahí suele estar «lo que pasó».
2. Mensajes repartidos a lo largo del año para cada persona, en proporción a lo
   que escribe pero con un mínimo para quien escribe poco.
3. Mensajes que provocaron risas (el mensaje anterior a un «jajaja»).
El resultado sale en orden cronológico dentro de cada bloque.
"""
from __future__ import annotations

import random
import re
from collections import defaultdict

from .parser import Chat, Message
from .stats import _laughs

PHONE = re.compile(r"(?<!\w)(?:\+?\d[\d\s.-]{7,}\d)(?!\w)")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
URL = re.compile(r"https?://\S+|www\.\S+", re.IGNORECASE)


def redact(text: str) -> str:
    text = URL.sub("[enlace]", text)
    text = EMAIL.sub("[email]", text)
    return PHONE.sub("[teléfono]", text)


def fmt(m: Message, max_len: int, alias: dict[str, str]) -> str:
    t = redact(m.text).replace("\n", " ⏎ ")
    if len(t) > max_len:
        t = t[: max_len - 1].rstrip() + "…"
    who = alias.get(m.author, m.author)
    return f"[{m.dt:%Y-%m-%d %H:%M}] {who}: {t}"


def build_sample(chat: Chat, year: int, budget: int = 60_000, max_len: int = 280,
                 top_days: int = 6, per_day: int = 60, seed: int = 7,
                 alias: dict[str, str] | None = None) -> str:
    alias = alias or {}
    rnd = random.Random(seed)
    msgs = [m for m in chat.messages if m.author and m.dt.year == year]
    msgs.sort(key=lambda m: m.dt)
    texts = [m for m in msgs if m.kind == "text" and m.text.strip()]
    if not texts:
        return ""
    used: set[int] = set()
    # Reservamos sitio para las cabeceras de los bloques: el tope total es estricto.
    n_blocks = top_days + 1 + len({m.author for m in texts})
    budget = max(0, budget - 140 - 70 * n_blocks)
    lines_len = 0
    blocks: list[tuple[str, list[Message]]] = []

    def take(candidates: list[Message], limit_chars: int) -> list[Message]:
        nonlocal lines_len
        out = []
        spent = 0
        for m in candidates:
            if id(m) in used:
                continue
            size = len(fmt(m, max_len, alias)) + 1
            if spent + size > limit_chars or lines_len + size > budget:
                continue
            used.add(id(m))
            out.append(m)
            spent += size
            lines_len += size
        return sorted(out, key=lambda m: m.dt)

    # 1) Días más movidos: hasta ~40 % del presupuesto.
    by_day: dict[str, list[Message]] = defaultdict(list)
    for m in texts:
        by_day[m.dt.date().isoformat()].append(m)
    busiest = sorted(by_day, key=lambda d: (-len(by_day[d]), d))[:top_days]
    day_budget = int(budget * 0.4 / max(1, len(busiest)))
    for d in sorted(busiest):
        day = by_day[d]
        if len(day) > per_day:  # nos quedamos con un tramo continuo y con el principio
            step = len(day) / per_day
            day = [day[int(i * step)] for i in range(per_day)]
        chosen = take(day, day_budget)
        if chosen:
            blocks.append((f"Día movido: {d} ({len(by_day[d])} mensajes de texto)", chosen))

    # 2) Mensajes que hicieron reír (el anterior a una risa de otra persona): ~10 %.
    funny = []
    for prev, cur in zip(texts, texts[1:]):
        if prev.author != cur.author and _laughs(cur.text) and not _laughs(prev.text) and len(prev.text) > 12:
            funny.append(prev)
    rnd.shuffle(funny)
    chosen = take(funny, int(budget * 0.1))
    if chosen:
        blocks.append(("Mensajes que provocaron risas", chosen))

    # 3) Por persona, repartido en el año: el resto del presupuesto.
    by_author: dict[str, list[Message]] = defaultdict(list)
    for m in texts:
        by_author[m.author].append(m)
    remaining = budget - lines_len
    total = len(texts)
    floor = remaining * 0.04
    weights = {a: max(floor, remaining * len(ms) / total) for a, ms in by_author.items()}
    scale = remaining / sum(weights.values())
    for a in sorted(by_author, key=lambda a: -len(by_author[a])):
        ms = [m for m in by_author[a] if len(m.text) > 3]
        # muestreo estratificado por mes, prefiriendo mensajes con algo de contenido
        per_month: dict[int, list[Message]] = defaultdict(list)
        for m in ms:
            per_month[m.dt.month].append(m)
        order = []
        pools = [sorted(v, key=lambda m: (-min(len(m.text), 120), rnd.random())) for _, v in sorted(per_month.items())]
        while any(pools):
            for pool in pools:
                if pool:
                    order.append(pool.pop(0))
        chosen = take(order, int(weights[a] * scale))
        if chosen:
            blocks.append((f"Mensajes de {alias.get(a, a)} a lo largo del año", chosen))

    out = [f"# Muestra de mensajes de {year} ({lines_len} caracteres aprox.)",
           "# Teléfonos, correos y enlaces sustituidos. ⏎ = salto de línea.", ""]
    for title, ms in blocks:
        out.append(f"## {title}")
        out.extend(fmt(m, max_len, alias) for m in ms)
        out.append("")
    return "\n".join(out)
