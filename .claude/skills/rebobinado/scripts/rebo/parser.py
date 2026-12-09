"""Lector de chats exportados de WhatsApp (Android e iOS, español e inglés).

Formatos admitidos (ejemplos):

    Android ES  14/3/26, 22:10 - Ana: hola
    Android ES  14/03/2026, 10:10 p. m. - Ana: hola
    Android EN  3/14/26, 10:10 PM - Ana: hi
    iOS ES      [14/3/26, 22:10:05] Ana: hola
    iOS EN      [3/14/26, 10:10:05 PM] Ana: hi

También acepta separadores «.» y «-» en la fecha, años de 2 o 4 dígitos,
mensajes multilínea, avisos de sistema, multimedia omitido, mensajes borrados
y mensajes editados. Se puede leer un .txt o el .zip tal cual lo exporta la app.
"""
from __future__ import annotations

import io
import re
import unicodedata
import zipfile
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

# Caracteres invisibles que WhatsApp mete por todas partes.
INVISIBLES = dict.fromkeys(map(ord, "‎‏‪‫‬‭‮﻿\u2066\u2067\u2068\u2069"), None)

HEADER = re.compile(
    r"""^\[?
    (?P<a>\d{1,4})[./-](?P<b>\d{1,2})[./-](?P<c>\d{1,4})   # fecha
    ,?\s+
    (?P<h>\d{1,2})[:.](?P<mi>\d{2})(?:[:.](?P<s>\d{2}))?    # hora
    (?:\s*(?P<ampm>[ap]\.?\s?m\.?))?                        # AM/PM, a. m./p. m.
    \]?
    (?:\s+-\s+|\s+)                                         # « - » (Android) o espacio (iOS)
    (?P<rest>.*)$""",
    re.VERBOSE | re.IGNORECASE,
)

# Texto que WhatsApp pone en lugar de la multimedia cuando se exporta «sin archivos».
MEDIA_PATTERNS = [
    ("image", r"^(imagen omitida|image omitted)$"),
    ("video", r"^(v[ií]deo omitido|video omitted)$"),
    ("audio", r"^(audio omitido|audio omitted)$"),
    ("sticker", r"^(sticker omitido|sticker omitted)$"),
    ("gif", r"^(gif omitido|gif omitted)$"),
    ("document", r"^(documento omitido|document omitted)$|\.(pdf|docx?|xlsx?|pptx?)\s*(•|$)"),
    ("contact", r"^(tarjeta de contacto omitida|contact card omitted)$|\.vcf\b"),
    ("media", r"^<(multimedia omitido|media omitted)>$"),
    ("media", r"\((archivo adjunto|file attached)\)$|^<(adjunto|attached): .+>$"),
    ("view_once", r"^(null|<ver una vez>|<view once>)$"),
]
MEDIA_PATTERNS = [(k, re.compile(p, re.IGNORECASE)) for k, p in MEDIA_PATTERNS]
ATTACHMENT_KIND = [
    ("image", re.compile(r"(PHOTO|IMG-|\.(jpe?g|png|heic|webp)\b)", re.I)),
    ("video", re.compile(r"(VIDEO|VID-|\.(mp4|mov|3gp)\b)", re.I)),
    ("audio", re.compile(r"(AUDIO|PTT-|AUD-|\.(opus|m4a|mp3|aac)\b)", re.I)),
    ("sticker", re.compile(r"(STICKER|STK-|\.webp\b)", re.I)),
]

DELETED = re.compile(
    r"^(se elimin[oó] este mensaje\.?|eliminaste este mensaje\.?|este mensaje fue eliminado\.?|"
    r"this message was deleted\.?|you deleted this message\.?)$",
    re.IGNORECASE,
)
EDITED = re.compile(r"\s*<(se edit[oó] este mensaje\.?|this message was edited)>\s*$", re.IGNORECASE)
POLL = re.compile(r"^(encuesta|poll):", re.IGNORECASE)
LOCATION = re.compile(r"^(ubicaci[oó]n|location)( en tiempo real| live)?:", re.IGNORECASE)

SYSTEM = re.compile(
    r"(cifrados de extremo a extremo|end-to-end encrypted|"
    r"cre[oó] (el|este) grupo|created (the )?group|"
    r"a[ñn]adi[oó] a |\ba[ñn]adiste a\b|\badded\b|"
    r"\bsali[oó]\b|\bsaliste\b|\bleft$|"
    r"elimin[oó] a |\bremoved\b|"
    r"se uni[oó] (usando|mediante|con)|joined using|"
    r"cambi[oó] (el asunto|el nombre|la descripci[oó]n|el icono|la imagen|su n[uú]mero|los ajustes)|"
    r"changed (the subject|the group|this group|their phone|the group description|the settings)|"
    r"ahora es admin|now an admin|ya no es admin|no longer an admin|"
    r"c[oó]digo de seguridad|security code|"
    r"mensajes temporales|disappearing messages|"
    r"fij[oó] un mensaje|pinned a message|"
    r"llamada perdida|missed (voice|video) call)",
    re.IGNORECASE,
)

MONTHS = range(1, 13)


@dataclass
class Message:
    dt: datetime
    author: str | None  # None = aviso del sistema
    text: str
    kind: str = "text"  # text, image, video, audio, sticker, gif, document, contact, media,
    #                     view_once, deleted, poll, location, system
    edited: bool = False
    raw_lines: int = 1

    @property
    def is_media(self) -> bool:
        return self.kind in {"image", "video", "audio", "sticker", "gif", "document", "contact", "media", "view_once"}


@dataclass
class Chat:
    messages: list[Message] = field(default_factory=list)
    date_order: str = "dmy"
    source: str = ""
    name: str = ""  # nombre del chat deducido del fichero, si se puede

    @property
    def authors(self) -> list[str]:
        seen = {}
        for m in self.messages:
            if m.author:
                seen[m.author] = seen.get(m.author, 0) + 1
        return [a for a, _ in sorted(seen.items(), key=lambda x: -x[1])]


def read_export(path: str | Path) -> tuple[str, str]:
    """Devuelve (texto, nombre_de_fichero) de un .txt o de un .zip exportado."""
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"No encuentro el fichero: {path}")
    if zipfile.is_zipfile(path):
        with zipfile.ZipFile(path) as z:
            txts = [n for n in z.namelist() if n.lower().endswith(".txt") and not n.startswith("__MACOSX")]
            if not txts:
                raise ValueError("El .zip no contiene ningún .txt de chat.")
            # iOS: _chat.txt. Android: «Chat de WhatsApp con X.txt». Si hay varios, el más grande.
            name = max(txts, key=lambda n: z.getinfo(n).file_size)
            data = z.read(name)
            # WhatsApp Web: el .zip lleva el nombre del grupo y dentro un chat.txt genérico.
            if Path(name).stem.lower() in ("chat", "_chat") and path.stem.strip().lower() not in (
                    "", "chat", "_chat", "whatsapp chat", "chat de whatsapp"):
                name = path.name
        return _decode(data), name
    return _decode(path.read_bytes()), path.name


def _decode(data: bytes) -> str:
    for enc in ("utf-8-sig", "utf-16", "latin-1"):
        try:
            text = data.decode(enc)
            if enc == "utf-16" and "\x00" in text:
                continue
            return text
        except UnicodeDecodeError:
            continue
    return data.decode("utf-8", errors="replace")


def chat_name_from_filename(filename: str) -> str:
    stem = Path(filename).stem
    for pre in ("Chat de WhatsApp con ", "WhatsApp Chat with ", "WhatsApp Chat - ", "Chat de WhatsApp - "):
        if stem.startswith(pre):
            return stem[len(pre):].strip()
    return "" if stem in ("_chat", "chat") else stem


def _clean(line: str) -> str:
    line = line.translate(INVISIBLES)
    # iOS y Android recientes usan espacios estrechos/no separables antes de AM/PM.
    return line.replace(" ", " ").replace(" ", " ").rstrip("\r\n")


def _detect_order(headers: list[tuple[int, int, int]]) -> str:
    """Decide si las fechas son día/mes/año, mes/día/año o año/mes/día."""
    if any(a > 31 for a, _, _ in headers):
        return "ymd"
    if any(a > 12 for a, _, _ in headers):
        return "dmy"
    if any(b > 12 for _, b, _ in headers):
        return "mdy"
    # Ambiguo (todos los números ≤ 12): probamos cuál da una secuencia más ordenada.
    def disorder(order: str) -> int:
        prev, bad = None, 0
        for a, b, c in headers:
            try:
                d = _make_date(order, a, b, c)
            except ValueError:
                return 10**9
            if prev and d < prev:
                bad += 1
            prev = d
        return bad
    return min(("dmy", "mdy"), key=disorder)  # empate → dmy


def _year(y: int) -> int:
    return y + 2000 if y < 100 else y


def _make_date(order: str, a: int, b: int, c: int) -> datetime:
    if order == "ymd":
        return datetime(_year(a), b, c)
    if order == "mdy":
        return datetime(_year(c), a, b)
    return datetime(_year(c), b, a)


def _hour24(h: int, ampm: str | None) -> int:
    if not ampm:
        return h
    pm = ampm.lower().startswith("p")
    if h == 12:
        return 12 if pm else 0
    return h + 12 if pm else h


def classify(text: str) -> tuple[str, str, bool]:
    """Devuelve (tipo, texto_limpio, editado)."""
    edited = False
    if EDITED.search(text):
        text = EDITED.sub("", text)
        edited = True
    t = text.strip()
    if DELETED.match(t):
        return "deleted", t, edited
    for kind, rx in MEDIA_PATTERNS:
        if rx.search(t):
            if kind == "media" and ("adjunt" in t.lower() or "attach" in t.lower()):
                for k2, rx2 in ATTACHMENT_KIND:
                    if rx2.search(t):
                        return k2, t, edited
            return kind, t, edited
    if POLL.match(t):
        return "poll", t, edited
    if LOCATION.match(t):
        return "location", t, edited
    return "text", text, edited


def _split_author(rest: str) -> tuple[str | None, str]:
    """Separa «Autor: texto». Si no hay autor plausible, es un aviso del sistema."""
    if ": " in rest:
        author, text = rest.split(": ", 1)
        if 0 < len(author) <= 60 and not any(ch in author for ch in "\"“”«»"):
            return author.strip(), text
    elif rest.endswith(":") and 0 < len(rest) <= 61:  # mensaje vacío
        return rest[:-1].strip(), ""
    return None, rest


def parse_text(text: str, source: str = "") -> Chat:
    lines = [_clean(l) for l in text.splitlines()]
    raw = []  # (match, line_index)
    for i, line in enumerate(lines):
        m = HEADER.match(line)
        if m:
            raw.append((i, m))
    if not raw:
        raise ValueError("No reconozco el formato: no hay ninguna línea con fecha y hora al principio. "
                         "¿Es una exportación de chat de WhatsApp?")
    order = _detect_order([(int(m["a"]), int(m["b"]), int(m["c"])) for _, m in raw])

    chat = Chat(date_order=order, source=source, name=chat_name_from_filename(source) if source else "")
    starts = {i: m for i, m in raw}
    cur: Message | None = None
    for i, line in enumerate(lines):
        m = starts.get(i)
        dt = None
        if m:
            try:
                d = _make_date(order, int(m["a"]), int(m["b"]), int(m["c"]))
                dt = d.replace(hour=_hour24(int(m["h"]), m["ampm"]), minute=int(m["mi"]),
                               second=int(m["s"] or 0))
            except ValueError:
                dt = None  # parecía una cabecera pero no es una fecha válida: es texto
        if dt is not None:
            author, body = _split_author(m["rest"])
            cur = Message(dt=dt, author=author, text=body)
            chat.messages.append(cur)
        elif cur is not None:
            cur.text += "\n" + line
            cur.raw_lines += 1
        # Las líneas antes del primer mensaje se ignoran.

    for msg in chat.messages:
        msg.text = msg.text.rstrip("\n")
        if msg.author is None:
            msg.kind = "system"
            continue
        kind, body, edited = classify(msg.text)
        msg.kind, msg.text, msg.edited = kind, body, edited
        # iOS escribe los avisos del sistema con el nombre del grupo como «autor».
        if kind == "text" and SYSTEM.search(msg.text) and len(msg.text) < 200 and "\n" not in msg.text:
            msg.kind = "system_candidate"

    _resolve_ios_system(chat)
    return chat


def _resolve_ios_system(chat: Chat) -> None:
    """Un «autor» que solo escribe avisos de sistema es el nombre del grupo (iOS)."""
    by_author: dict[str, list[Message]] = {}
    for m in chat.messages:
        if m.author:
            by_author.setdefault(m.author, []).append(m)
    group_names = {a for a, ms in by_author.items() if all(x.kind == "system_candidate" for x in ms)}
    for m in chat.messages:
        if m.kind == "system_candidate":
            if m.author in group_names:
                chat.name = m.author  # más fiable que el nombre del fichero
                m.author = None
                m.kind = "system"
            else:
                m.kind = "text"


def parse_file(path: str | Path, merge: dict[str, str] | None = None) -> Chat:
    text, name = read_export(path)
    chat = parse_text(text, source=name)
    if merge:
        for m in chat.messages:
            if m.author in merge:
                m.author = merge[m.author]
    return chat


def normalize(s: str) -> str:
    """Minúsculas sin tildes (salvo la ñ), para comparar palabras."""
    s = s.lower().replace("ñ", "\0")
    s = "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")
    return s.replace("\0", "ñ")
