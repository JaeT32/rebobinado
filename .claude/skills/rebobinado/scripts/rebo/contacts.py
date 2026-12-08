"""Contactos sin nombre: autores que WhatsApp exporta como número de teléfono.

Si alguien del grupo no está en los contactos de quien exporta, su «nombre» es su
número («+34 600 00 00 00: hola»). Ese número no debe llegar al modelo ni a la página:
antes de calcular nada, cada autor-número pasa a ser un alias estable y determinista
(«Contacto 1», «Contacto 2»… por orden de mensajes en el año) o el nombre que elija la
persona usuaria con --alias. El mismo alias sustituye al número dentro del texto de
los mensajes, escrito con cualquier formato (espacios, guiones, puntos, paréntesis,
prefijo + o 00) y también en menciones («@34600000000»).
"""
from __future__ import annotations

import re
from collections import Counter

from .parser import Chat

# Un autor es un número si solo tiene dígitos, espacios, guiones, puntos, paréntesis y un
# + inicial, con al menos 7 dígitos.
PHONE_AUTHOR = re.compile(r"^\+?[\d\s().\-]+$")
SEP = r"[\s().\-]*"
LABELS = {"es": "Contacto", "en": "Contact"}


def digits(s: str) -> str:
    return re.sub(r"\D", "", s)


def is_phone(author: str | None) -> bool:
    return bool(author) and bool(PHONE_AUTHOR.match(author.strip())) and len(digits(author)) >= 7


def _split_country(author: str) -> tuple[str, str]:
    """(prefijo de país, número nacional). WhatsApp escribe «+34 600 11 22 33»: si el
    autor empieza por + y tiene separadores, el primer grupo es el prefijo."""
    a = author.strip()
    if a.startswith("+"):
        m = re.match(r"\+\s*(\d{1,3})[\s().\-]+(.*)$", a)
        if m and len(digits(m.group(2))) >= 6:
            return m.group(1), digits(m.group(2))
    return "", digits(a)


def phone_pattern(author: str) -> re.Pattern:
    """Expresión que encuentra ese número en un texto, con cualquier formato."""
    cc, national = _split_country(author)
    body = SEP.join(national)
    # Un 0 nacional delante, a veces entre paréntesis: «07700 900123», «+44 (0) 7700 900123».
    trunk = rf"(?:\(?0\)?{SEP})?"
    if cc:
        # +34 600…, 0034 600…, 34600… o solo el número nacional.
        prefix = rf"(?:(?:\+|00)?{SEP}{SEP.join(cc)}{SEP})?{trunk}"
    else:
        prefix = rf"(?:\+|00)?{SEP}{trunk}"
    return re.compile(rf"(?<![\w+])(@?){prefix}\(?{body}(?!\d)")


def _label(lang: str) -> str:
    return LABELS.get(lang, LABELS["es"])


def parse_alias(values: list[str] | None, option: str = "--alias") -> dict[str, str]:
    out = {}
    for v in values or []:
        if "=" not in v:
            raise SystemExit(f"{option} espera «Contacto 1=Nombre», no {v!r}")
        a, b = v.split("=", 1)
        if not b.strip():
            raise SystemExit(f"{option}: falta el nombre en {v!r}")
        out[a.strip()] = b.strip()
    return out


def anonymize(chat: Chat, year: int | None = None, names: dict[str, str] | None = None,
              lang: str | None = None) -> dict[str, dict]:
    """Sustituye en el chat los autores-número por su alias, también dentro del texto.

    `names` permite ponerles nombre: la clave puede ser el alias («Contacto 1») o el
    propio número (con cualquier formato). Devuelve {número: {"alias", "named", "messages"}}
    en el orden de los alias.
    """
    names = names or {}
    phones = Counter(m.author for m in chat.messages if is_phone(m.author))
    if not phones:
        return {}
    in_year = Counter(m.author for m in chat.messages
                      if m.author in phones and (year is None or m.dt.year == year))
    first = {}
    for i, m in enumerate(chat.messages):
        if m.author in phones:
            first.setdefault(m.author, i)
    # Orden estable: más mensajes en el año, luego en todo el chat, luego quien escribió antes.
    order = sorted(phones, key=lambda a: (-in_year[a], -phones[a], first[a]))
    if lang is None:
        from .stats import guess_lang
        lang = guess_lang(m.text for m in chat.messages if m.kind == "text")
    label = _label(lang)
    taken = {m.author for m in chat.messages if m.author and m.author not in phones}
    by_digits = {digits(k): v for k, v in names.items() if is_phone(k)}

    result: dict[str, dict] = {}
    n = 0
    for author in order:
        n += 1
        while f"{label} {n}" in taken:
            n += 1
        alias = f"{label} {n}"
        name = names.get(alias) or names.get(author) or by_digits.get(digits(author))
        result[author] = {"alias": name or alias, "label": alias, "named": bool(name),
                          "messages": in_year[author] if year else phones[author]}

    # Los números largos primero, para no sustituir un número que está dentro de otro.
    patterns = [(phone_pattern(a), info["alias"])
                for a, info in sorted(result.items(), key=lambda x: -len(digits(x[0])))]
    for m in chat.messages:
        if m.author in result:
            m.author = result[m.author]["alias"]
        if m.text and any(ch.isdigit() for ch in m.text):
            for rx, alias in patterns:
                m.text = rx.sub(lambda mt, a=alias: mt.group(1) + a, m.text)
    return result


def unnamed_notice(result: dict[str, dict], cmd: str = "--alias") -> str:
    """Aviso para la terminal: cuántos contactos sin nombre hay y cómo ponérselo."""
    pending = [i for i in result.values() if not i["named"] and not i.get("excluded")]
    if not pending:
        return ""
    labels = ", ".join(f"{i['alias']} ({i['messages']} mensaje{'s' if i['messages'] != 1 else ''})"
                       for i in pending)
    n = len(pending)
    first = pending[0]["alias"]
    return (f"Hay {n} contacto{'s' if n != 1 else ''} sin nombre (en el chat aparece{'n' if n != 1 else ''} "
            f"con su número de teléfono): {labels}.\n"
            f"El número no sale de tu ordenador; en su lugar se usa ese alias. Para ponerle un nombre:\n"
            f"  {cmd} '{first}=Nombre'   (repetible)")


def load_chat(path, merge: dict[str, str] | None = None, names: dict[str, str] | None = None,
              exclude: list[str] | None = None, year: int | None = None):
    """Lee el chat y aplica, en este orden: alias de contactos sin nombre, --merge y --exclude.

    Devuelve (chat, año, contactos). Común a la skill (rebobinado.py) y al lanzador, para que
    stats.json, muestra.txt y la página usen siempre los mismos alias.
    """
    from .parser import parse_file
    from .stats import default_year

    chat = parse_file(path)
    merge = dict(merge or {})
    names = dict(names or {})
    # «--merge "+34 600…=Ana"» sigue valiendo: es poner nombre a un contacto sin nombre.
    for k in [k for k in merge if is_phone(k)]:
        names.setdefault(k, merge.pop(k))
    year = year or default_year(chat)
    contacts = anonymize(chat, year, names)
    for m in chat.messages:
        if m.author in merge:
            m.author = merge[m.author]
    if exclude:
        drop = set()
        for e in exclude:
            drop.add(e)
            for author, info in contacts.items():
                if e in (info["alias"], info["label"]) or (is_phone(e) and digits(e) == digits(author)):
                    drop.add(info["alias"])
                    info["excluded"] = True
        chat.messages = [m for m in chat.messages if m.author not in drop]
    return chat, year, contacts
