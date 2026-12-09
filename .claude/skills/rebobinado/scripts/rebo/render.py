"""Genera la página HTML autocontenida (un solo fichero, CSS y JS en línea)."""
from __future__ import annotations

import html
import json
import re
import xml.etree.ElementTree as ET
from datetime import date
from pathlib import Path

from .humor import merge_defaults, slugify

ASSETS = Path(__file__).resolve().parent / "assets"
DEFAULT_CREDIT_URL = "https://github.com/jaet32/rebobinado"
THEMES = ["coral", "violet", "lime", "night", "pink", "forest", "sun"]
MAX_AVATARS = 5
# Colores expresivos de la marca (Brand Kit v1.0, ver DESIGN.md en la raíz)
AVATAR_COLORS = ["#FF3FA5", "#FF7A2F", "#FFD600", "#D6FF3F", "#39F98A", "#2AD4FF", "#7B5CFF", "#FF72B8"]
# Lockup horizontal (isotipo + nombre) para fondos oscuros, del Brand Kit v1.0
LOCKUP_SVG = (ASSETS / "horizontal-color-dark.svg").read_text(encoding="utf-8").strip()
HEART_SVG = ('<svg class="heart" viewBox="0 0 24 24" aria-hidden="true">'
             '<path d="M12 21.35l-1.45-1.32C5.4 15.36 2 12.28 2 8.5 2 5.42 4.42 3 7.5 3'
             'c1.74 0 3.41.81 4.5 2.09C13.09 3.81 14.76 3 16.5 3 19.58 3 22 5.42 22 8.5'
             'c0 3.78-3.4 6.86-8.55 11.54L12 21.35z"/></svg>')
E = html.escape

T = {
    "es": {
        "months": "Ene Feb Mar Abr May Jun Jul Ago Sep Oct Nov Dic".split(),
        "months_long": "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split(),
        "weekdays": "lunes martes miércoles jueves viernes sábados domingos".split(),
        "your_year": "Vuestro {year}",
        "intro": "{total} mensajes y {people} personas. Toca una tarjeta para ver su historia: toca a la derecha para avanzar y a la izquierda para volver.",
        "group": "El grupo", "people": "Cada persona", "group_sub": "La historia del grupo",
        "made": "Hecho con", "close": "Cerrar", "pause": "Pausar", "play": "Reanudar",
        "prev": "Anterior", "next": "Siguiente", "card": "Tarjeta {n} de {total}",
        "cover_line": "Vuestro año en el grupo, rebobinado.",
        "sent": "Este año habéis mandado", "messages": "mensajes",
        "between": "entre {people} personas. Unos {per_day} al día.",
        "theme": "El tema del año", "topics": "De lo que más se habló", "top5": "Top temas",
        "big_day": "El día que ardió el grupo", "big_day_n": "Otro día movido",
        "in_one_day": "mensajes en un solo día",
        "rhythm": "El ritmo del año", "best_month": "Mes más movido: {m} ({n}).", "worst_month": "El más tranquilo: {m} ({n}).",
        "clock": "Cuándo habláis", "peak": "Hora punta", "fav_day": "Lo vuestro son los {d}.",
        "night": "{n} mensajes entre las 0:00 y las 6:00.",
        "ticket": "Ticket del año", "t_msgs": "Mensajes", "t_media": "Fotos, vídeos y audios", "t_laughs": "Mensajes con risas",
        "t_deleted": "Mensajes borrados", "t_emoji": "Emoji estrella", "t_streak": "Racha de días seguidos", "t_silence": "Silencio más largo",
        "days": "días",
        "writers": "Quién le da más al pulgar", "top_writers": "Top escritores",
        "quotes": "Frases del año", "awards": "Premios del grupo", "summary": "Resumen",
        "s_msgs": "Mensajes", "s_people": "Personas", "s_day": "Día récord",
        "thanks": "Gracias, {name}",
        "p_kicker": "Tu {year}", "p_cover": "Este año en el grupo has sido…",
        "p_sent": "Has mandado", "p_rank": "mensajes. Puesto {rank} de {people}.",
        "p_rank1": "Eres el grupo. El grupo eres tú.", "p_share": "El {share} % de todo lo que se dijo.",
        "p_topics": "De lo que más hablas", "p_quote": "Tu frase del año",
        "p_hour": "Tu hora punta", "p_first": "Fuiste el primer mensaje del día {n} veces.",
        "p_night": "Y {n} mensajes de madrugada.",
        "profile": ["Perfil madrugador.", "Perfil de mañana.", "Perfil de sobremesa.", "Perfil de tarde.", "Perfil nocturno."],
        "p_status": "Tu estado con {x}", "p_status_default": "el grupo",
        "p_highlights": "Lo que más brilla", "p_award": "Tu premio", "p_emoji": "Emoji favorito",
        "p_avg": "Caracteres por mensaje", "p_words": "Tus palabras",
        "s_rank": "Puesto", "s_award": "Premio",
    },
    "en": {
        "months": "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(),
        "months_long": "January February March April May June July August September October November December".split(),
        "weekdays": "Mondays Tuesdays Wednesdays Thursdays Fridays Saturdays Sundays".split(),
        "your_year": "Your {year}",
        "intro": "{total} messages and {people} people. Tap a card to see its story: tap right to go forward, left to go back.",
        "group": "The group", "people": "Everyone", "group_sub": "The group's story",
        "made": "Made with", "close": "Close", "pause": "Pause", "play": "Resume",
        "prev": "Previous", "next": "Next", "card": "Card {n} of {total}",
        "cover_line": "Your year in the group, rewound.",
        "sent": "This year you sent", "messages": "messages",
        "between": "between {people} people. About {per_day} a day.",
        "theme": "Theme of the year", "topics": "What you talked about", "top5": "Top topics",
        "big_day": "The day the chat caught fire", "big_day_n": "Another big day",
        "in_one_day": "messages in a single day",
        "rhythm": "The rhythm of the year", "best_month": "Busiest month: {m} ({n}).", "worst_month": "Quietest: {m} ({n}).",
        "clock": "When you talk", "peak": "Peak hour", "fav_day": "Your thing is {d}.",
        "night": "{n} messages between midnight and 6 am.",
        "ticket": "Receipt of the year", "t_msgs": "Messages", "t_media": "Photos, videos, audios", "t_laughs": "Messages with laughs",
        "t_deleted": "Deleted messages", "t_emoji": "Star emoji", "t_streak": "Longest daily streak", "t_silence": "Longest silence",
        "days": "days",
        "writers": "Who types the most", "top_writers": "Top writers",
        "quotes": "Quotes of the year", "awards": "Group awards", "summary": "Summary",
        "s_msgs": "Messages", "s_people": "People", "s_day": "Record day",
        "thanks": "Thanks, {name}",
        "p_kicker": "Your {year}", "p_cover": "This year in the group you were…",
        "p_sent": "You sent", "p_rank": "messages. Rank {rank} of {people}.",
        "p_rank1": "You are the group. The group is you.", "p_share": "{share}% of everything that was said.",
        "p_topics": "What you talk about", "p_quote": "Your quote of the year",
        "p_hour": "Your peak hour", "p_first": "You sent the first message of the day {n} times.",
        "p_night": "And {n} messages in the small hours.",
        "profile": ["Early bird.", "Morning person.", "Lunchtime talker.", "Afternoon type.", "Night owl."],
        "p_status": "Relationship status with {x}", "p_status_default": "the group",
        "p_highlights": "Highlights", "p_award": "Your award", "p_emoji": "Favourite emoji",
        "p_avg": "Characters per message", "p_words": "Your words",
        "s_rank": "Rank", "s_award": "Award",
    },
}


def _num(n, lang):
    s = f"{n:,}"
    return s.replace(",", ".") if lang == "es" else s


def _date_long(iso: str, lang: str) -> str:
    d = date.fromisoformat(iso)
    if lang == "es":
        return f"{d.day} de {T['es']['months_long'][d.month - 1]}"
    return f"{T['en']['months_long'][d.month - 1]} {d.day}"


class Deck:
    """Lista de tarjetas con temas de color rotando."""

    def __init__(self, offset: int = 0):
        self.cards: list[str] = []
        self.i = offset

    def add(self, inner: str, label: str, extra: str = "", theme: str | None = None):
        theme = theme or THEMES[self.i % len(THEMES)]
        self.i += 1
        self.cards.append(
            f'<section class="card t-{theme} {extra}" role="group" aria-roledescription="slide" aria-label="{E(label)}">'
            '<i class="blob b1"></i><i class="blob b2"></i><i class="blob b3"></i><i class="grain"></i>'
            f"{inner}</section>"
        )


def _bars(values, labels, cls=""):
    mx = max(values) or 1
    top = values.index(mx)
    out = [f'<div class="bars {cls}" aria-hidden="true">']
    for k, (v, lab) in enumerate(zip(values, labels)):
        h = max(2, round(100 * v / mx))
        out.append(f'<div><span style="height:{h}%"{" class=top" if k == top else ""}></span><em>{E(lab)}</em></div>')
    out.append("</div>")
    return "".join(out)


def _hsize(text: str, base: str = "") -> str:
    """Clase de tamaño para un titular en mayúsculas: baja un escalón si hay palabras largas."""
    longest = max((len(w) for w in text.split()), default=0)
    steps = ["xl", "", "sm", "xs"]
    i = steps.index(base)
    if longest > 7 and base == "xl":
        i += 1
    if longest > 10:
        i += 1
    if longest > 14 or len(text) > 34:
        i += 1
    return "h " + steps[min(i, len(steps) - 1)]


def _qsize(text: str) -> str:
    return "q xl" if len(text) <= 28 else "q" if len(text) <= 90 else "q sm"


def _ticket(rows):
    return '<div class="ticket">' + "".join(f"<div><span>{E(str(a))}</span><span>{E(str(b))}</span></div>" for a, b in rows) + "</div>"


def _initials(name: str) -> str:
    """Iniciales para el avatar: primeras letras de las dos primeras palabras."""
    words = [w for w in name.split() if w]
    if not words:
        return "?"
    if len(words) == 1:
        return words[0][:2].upper()
    return (words[0][0] + words[1][0]).upper()


def _avatar_color(name: str) -> str:
    return AVATAR_COLORS[sum(map(ord, name)) % len(AVATAR_COLORS)]


def _avatars_html(names: list[str]) -> str:
    """Pila de avatares con iniciales (sin imágenes externas: la página es autocontenida)."""
    shown = names[:MAX_AVATARS]
    extra = len(names) - len(shown)
    out = [f'<span class="avatar" style="background:{_avatar_color(nm)}" title="{E(nm)}">{E(_initials(nm))}</span>'
           for nm in shown]
    if extra > 0:
        out.append(f'<span class="avatar more" title="+{extra} personas más">+{extra}</span>')
    return f'<span class="avatars">{"".join(out)}</span>'


def _unique_ids(svg: str, uid: str) -> str:
    """Prefija los id del SVG para que dos copias en la misma página no colisionen."""
    for i in sorted(set(re.findall(r'id="([^"]+)"', svg)), key=len, reverse=True):
        svg = svg.replace(f'id="{i}"', f'id="{i}-{uid}"').replace(f'#{i})', f'#{i}-{uid})')
    return svg


LOGO_MAX_BYTES = 512 * 1024  # tamaño máximo del logo SVG personalizado

_SVG_NS = "http://www.w3.org/2000/svg"

# Lista blanca de elementos gráficos permitidos en un logo. Todo lo que no esté
# aquí (script, foreignObject, animate, set, iframe, a, handler…) se rechaza:
# la página generada se abre en el navegador, así que un SVG activo sería XSS.
_LOGO_ALLOWED_TAGS = {
    "svg", "g", "path", "rect", "circle", "ellipse", "line", "polyline", "polygon",
    "text", "tspan", "defs", "symbol", "use", "clippath", "mask",
    "lineargradient", "radialgradient", "stop", "title", "desc", "style", "image",
}

# CSS con referencias externas (@import, url() fuera de #id, expression) o cualquier
# handler de evento (onclick=, onload=, onbegin=…) es un vector de ejecución.
_LOGO_CSS_BAD = re.compile(r"url\s*\((?!#)|@import|expression\s*\(", re.IGNORECASE)


def validate_logo_svg(path) -> str:
    """Valida un logo SVG personalizado de forma estricta y devuelve su texto.

    Reglas: XML bien formado, sin DOCTYPE/ENTITY, tamaño acotado, solo elementos
    gráficos de la lista blanca y del namespace SVG, sin handlers de evento y con
    referencias puramente locales (href="#id" o data:image/ en <image>).
    Lanza SystemExit con un mensaje claro si el fichero no cumple.
    """
    p = Path(path)
    try:
        svg = p.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as e:
        raise SystemExit(f"--logo: no puedo leer {p}: {e}")
    if len(svg.encode("utf-8")) > LOGO_MAX_BYTES:
        raise SystemExit(f"--logo: {p} supera el tamaño máximo ({LOGO_MAX_BYTES // 1024} KB)")
    low = svg.lower()
    if "<!doctype" in low or "<!entity" in low:
        raise SystemExit(f"--logo: {p} no debe declarar DOCTYPE ni ENTITY")
    try:
        root = ET.fromstring(svg)
    except ET.ParseError:
        raise SystemExit(f"--logo: {p} no es un XML/SVG bien formado")
    if root.tag not in ("{" + _SVG_NS + "}svg", "svg"):
        # Sin raíz <svg>, <style>/<image> quedarían fuera de contexto al incrustarse
        # en el HTML (estilos a todo el documento, <image src> mapeado a <img>).
        raise SystemExit(f"--logo: {p} debe tener como raíz un elemento <svg>")
    for el in root.iter():
        tag = el.tag
        if not isinstance(tag, str):  # comentarios, processing instructions
            continue
        if tag.startswith("{"):
            ns, _, local = tag[1:].partition("}")
            if ns != _SVG_NS:
                raise SystemExit(f"--logo: {p} contiene un elemento fuera del namespace SVG (<{local}>)")
        else:
            local = tag
        if local.lower() not in _LOGO_ALLOWED_TAGS:
            raise SystemExit(f"--logo: {p} contiene un elemento no permitido (<{local}>)")
        is_image = local.lower() == "image"
        for attr, val in el.attrib.items():
            aname = attr[1:].partition("}")[2] if attr.startswith("{") else attr
            aname = aname.lower()
            if aname.startswith("on"):
                raise SystemExit(f"--logo: {p} contiene un handler de evento ({aname}=…)")
            if aname == "href" or aname == "src":
                if val.startswith("#") or (is_image and val.startswith("data:image/")):
                    continue
                raise SystemExit(f"--logo: {p} contiene una referencia no local ({aname}=\"{val[:60]}…\")")
            if _LOGO_CSS_BAD.search(val):
                # Atributos de presentación (fill, filter, clip-path, mask…) también
                # aceptan url(); sin este chequeo permitirían fetches externos.
                raise SystemExit(f"--logo: {p} contiene CSS con referencias externas en el atributo {aname}")
            if aname == "style" and "\\" in val:
                # Los escapes CSS (u\72 l, @\69 mport) evaden la regex anterior
                # porque el navegador los resuelve a url(/@import legítimos.
                raise SystemExit(f"--logo: {p} contiene CSS escapado (barra invertida) en style")
        if local.lower() == "style" and el.text:
            if _LOGO_CSS_BAD.search(el.text):
                raise SystemExit(f"--logo: {p} contiene CSS con referencias externas en <style>")
            if "\\" in el.text:
                raise SystemExit(f"--logo: {p} contiene CSS escapado (barra invertida) en <style>")
    return svg


def _credit_html(t, credit_url: str, avatar_names: list[str], logo_svg: str | None = None,
                 uid: str = "a") -> str:
    # «Hecho con ♥ [logo] Rebobinado»: el nombre es el hipervínculo, sin mostrar el repo.
    if logo_svg:
        # Logo personalizado: isotipo/logo + nombre escrito, ya que no hay lockup oficial
        brand = (f'<span class="brand">{_unique_ids(logo_svg, uid)}</span>'
                 f'<span class="name">Rebobinado</span>')
    else:
        brand = f'<span class="brand">{_unique_ids(LOCKUP_SVG, uid)}</span>'
    link = (f'<a class="credit-link" href="{E(credit_url)}" target="_blank" rel="noopener" '
            f'aria-label="Rebobinado">{brand}</a>')
    return f'<span>{E(t["made"])}</span>{HEART_SVG}{link} {_avatars_html(avatar_names)}'


def _profile(hour: int, t) -> str:
    if hour < 7:
        return t["profile"][0] if hour >= 5 else t["profile"][4]
    return t["profile"][1 if hour < 13 else 2 if hour < 16 else 3 if hour < 21 else 4]


def build_html(stats: dict, humor: dict | None, credit_url: str = DEFAULT_CREDIT_URL,
               logo_svg: str | None = None) -> str:
    H = merge_defaults(humor, stats)
    lang = H.get("lang", "es")
    t = T[lang]
    g = H["group"]
    year = stats["year"]
    persons = {p["name"]: p for p in stats["persons"]}
    display = {p["author"]: (p.get("display_name") or p["author"]) for p in H["people"]}

    def name(author):
        return display.get(author, author)

    # ---------- historia del grupo ----------
    d = Deck()
    d.add(f'<p class="k">{E(g["title"])}</p><p class="mega">{str(year)[:2]}<br>{str(year)[2:]}</p>'
          f'<p class="l">{E(g.get("tagline") or t["cover_line"])}</p>', g["title"])
    d.add(f'<p class="k">{t["sent"]}</p><p class="num">{_num(stats["total"], lang)}</p>'
          f'<p class="l">{t["messages"]} {E(t["between"].format(people=stats["people"], per_day=str(stats["per_day"]).replace(".", "," if lang == "es" else ".")))}</p>'
          + (f'<p class="s">{E(g["total_comment"])}</p>' if g.get("total_comment") else ""), t["sent"])
    if g.get("theme"):
        d.add(f'<p class="k">{t["theme"]}</p><p class="{_hsize(g["theme"]["title"])}">{E(g["theme"]["title"])}</p>'
              + (f'<p class="l">{E(g["theme"]["text"])}</p>' if g["theme"].get("text") else ""), t["theme"])
    if g.get("topics"):
        items = "".join(f"<li><b>{k}</b><span>{E(x)}</span></li>" for k, x in enumerate(g["topics"][:6], 1))
        d.add(f'<p class="k">{t["topics"]}</p><p class="h sm">{t["top5"]}</p><ol class="rank">{items}</ol>', t["topics"])
    for k, bd in enumerate(g.get("big_days", [])[:3]):
        n = stats["by_day"].get(bd["date"], 0)
        d.add(f'<p class="k">{t["big_day"] if k == 0 else t["big_day_n"]}</p><p class="{_hsize(_date_long(bd["date"], lang), "sm")}">{E(_date_long(bd["date"], lang))}</p>'
              f'<p class="num">{n}</p><p class="l">{t["in_one_day"]}</p>'
              f'<p class="q sm">{E(bd["title"])}</p>' + (f'<p class="s">{E(bd["text"])}</p>' if bd.get("text") else ""),
              t["big_day"])
    bm = stats["by_month"]
    active = [(v, i) for i, v in enumerate(bm) if v]
    best = max(active)
    worst = min(active)
    d.add(f'<p class="k">{t["rhythm"]}</p>' + _bars(bm, [m[0] for m in t["months"]])
          + f'<p class="l">{E(t["best_month"].format(m=t["months_long"][best[1]], n=best[0]))}</p>'
          f'<p class="s">{E(t["worst_month"].format(m=t["months_long"][worst[1]], n=worst[0]))}</p>', t["rhythm"])
    bh = stats["by_hour"]
    peak = bh.index(max(bh))
    fav = stats["by_weekday"].index(max(stats["by_weekday"]))
    d.add(f'<p class="k">{t["clock"]}</p><p class="k">{t["peak"]}</p><p class="num">{peak}:00</p>'
          + _bars(bh, [str(h) if h % 6 == 0 else "" for h in range(24)], "hours")
          + f'<p class="l">{E(t["fav_day"].format(d=t["weekdays"][fav]))}</p>'
          f'<p class="s">{E(t["night"].format(n=stats["night"]))}</p>', t["clock"])
    emoji = stats["top_emojis"][0] if stats["top_emojis"] else None
    rows = [(t["ticket"], year), (t["t_msgs"], _num(stats["total"], lang)), (t["t_media"], _num(stats["media"], lang)),
            (t["t_laughs"], _num(stats["laughs"], lang)), (t["t_deleted"], stats["deleted"]),
            (t["t_streak"], f'{stats["longest_streak"]} {t["days"]}'), (t["t_silence"], f'{stats["longest_silence"]} {t["days"]}')]
    if emoji:
        rows.insert(4, (t["t_emoji"], f"{emoji[0]} ×{emoji[1]}"))
    d.add(_ticket(rows), t["ticket"])
    top = stats["persons"][:5]
    items = "".join(f'<li><b>{k}</b><span>{E(name(p["name"]))}</span><em>{_num(p["messages"], lang)}</em></li>' for k, p in enumerate(top, 1))
    d.add(f'<p class="k">{t["writers"]}</p><p class="h sm">{t["top_writers"]}</p><ol class="rank">{items}</ol>', t["top_writers"])
    if g.get("quotes"):
        qs = "".join(f'<p class="q sm">«{E(q["text"])}»</p>' + (f'<p class="who">— {E(q["author"])}</p>' if q.get("author") else "")
                     for q in g["quotes"][:4])
        d.add(f'<p class="k">{t["quotes"]}</p>{qs}', t["quotes"])
    awards = g.get("awards", [])[:8]
    for k in range(0, len(awards), 4):  # máximo 4 premios por tarjeta
        aw = "".join(f'<li><b>{E(a["title"])}: {E(a["winner"])}</b>{E(a.get("reason", ""))}</li>' for a in awards[k:k + 4])
        d.add(f'<p class="k">{t["awards"]}</p><ul class="pts awards">{aw}</ul>', t["awards"])
    rec = stats["top_days"][0]
    tops = g.get("topics") or [w for w, _ in stats["top_words"][:5]]
    d.add(f'<p class="k">{t["summary"]}</p><div class="sum-grid"><div><p>{t["top5"]}</p><ol>'
          + "".join(f"<li>{E(x)}</li>" for x in tops[:5])
          + f'</ol></div><div><p>{t["s_msgs"]}<b>{_num(stats["total"], lang)}</b></p><p>{t["s_people"]}<b>{stats["people"]}</b></p>'
          f'<p>{t["s_day"]}<b>{rec["messages"]}</b></p></div></div>'
          f'<p class="h sm">{E(g.get("closing") or t["thanks"].format(name=g["title"]))}</p>', t["summary"], "summary")
    stories = [("grupo" if lang == "es" else "group", g["title"], t["group_sub"], d.cards)]

    # ---------- una historia por persona ----------
    used = {stories[0][0]}
    for k, h in enumerate(H["people"]):
        p = persons[h["author"]]
        nm = name(h["author"])
        sid = slugify(nm)
        base, n = sid, 2
        while sid in used:
            sid, n = f"{base}-{n}", n + 1
        used.add(sid)
        d = Deck(offset=k + 1)
        d.add(f'<p class="k">{E(t["p_kicker"].format(year=year))}</p><p class="{_hsize(nm, "xl")}">{E(nm)}</p>'
              f'<p class="l">{t["p_cover"]}</p><p class="q">{E(h["character"])}</p>', nm)
        sub = t["p_rank1"] if p["rank"] == 1 else t["p_share"].format(share=str(p["share"]).replace(".", "," if lang == "es" else "."))
        d.add(f'<p class="k">{t["p_sent"]}</p><p class="num">{_num(p["messages"], lang)}</p>'
              f'<p class="l">{E(t["p_rank"].format(rank=p["rank"], people=stats["people"]))}</p><p class="s">{E(sub)}</p>', t["p_sent"])
        if h.get("topics"):
            d.add(f'<p class="k">{t["p_topics"]}</p><p class="q">{E(h["topics"])}</p>', t["p_topics"])
        if h.get("quote"):
            d.add(f'<p class="k">{t["p_quote"]}</p><p class="{_qsize(h["quote"])}">«{E(h["quote"])}»</p>', t["p_quote"])
        night = f'<p class="s">{E(t["p_night"].format(n=p["night"]))}</p>' if p["night"] >= 3 else ""
        d.add(f'<p class="k">{t["p_hour"]}</p><p class="num">{p["peak_hour"]}:00</p>'
              + _bars(p["by_hour"], [str(x) if x % 6 == 0 else "" for x in range(24)], "hours")
              + f'<p class="l">{E(_profile(p["peak_hour"], t))}</p><p class="s">{E(t["p_first"].format(n=p["first_of_day"]))}</p>{night}',
              t["p_hour"])
        if h.get("status"):
            x = h.get("status_with") or t["p_status_default"]
            d.add(f'<p class="k">{E(t["p_status"].format(x=x))}</p><p class="{_hsize(h["status"])}">{E(h["status"])}</p>', t["p_status"].format(x=x))
        em = p["top_emojis"][0][0] if p["top_emojis"] else "—"
        rows = [(nm, year), (t["t_msgs"], _num(p["messages"], lang)), (t["t_media"], p["media"]),
                (t["t_laughs"], p["laughs"]), (t["t_deleted"], p["deleted"]),
                (t["p_avg"], str(p["avg_length"]).replace(".", "," if lang == "es" else ".")), (t["p_emoji"], em)]
        d.add(_ticket(rows), t["ticket"])
        if h.get("highlights"):
            d.add(f'<p class="k">{t["p_highlights"]}</p><ul class="pts">'
                  + "".join(f"<li>{E(x)}</li>" for x in h["highlights"][:4]) + "</ul>", t["p_highlights"])
        aw = h.get("award") or {"title": h["character"]}
        d.add(f'<p class="k">{t["p_award"]}</p><p class="{_hsize(aw["title"], "sm")}">{E(aw["title"])}</p>'
              + (f'<p class="l">{E(aw["reason"])}</p>' if aw.get("reason") else "")
              + f'<div class="sum-grid"><div><p>{t["s_msgs"]}<b>{_num(p["messages"], lang)}</b></p></div>'
              f'<div><p>{t["s_rank"]}<b>#{p["rank"]}</b></p></div></div>'
              f'<p class="h sm">{E(t["thanks"].format(name=nm))}</p>', t["p_award"], "summary")
        stories.append((sid, nm, h["character"], d.cards))

    avatar_names = []
    for h in H["people"]:
        nm = name(h["author"])
        if nm not in avatar_names:
            avatar_names.append(nm)
    return _page(stories, stats, g, t, lang, credit_url, logo_svg, avatar_names)


def _page(stories, stats, g, t, lang, credit_url, logo_svg=None, avatar_names=()):
    css = (ASSETS / "style.css").read_text(encoding="utf-8")
    js = (ASSETS / "player.js").read_text(encoding="utf-8")
    labels = json.dumps({"card": t["card"], "pause": t["pause"], "play": t["play"]}, ensure_ascii=False)
    tiles_group, tiles_people = [], []
    for k, (sid, title, sub, _) in enumerate(stories):
        theme = THEMES[k % len(THEMES)]
        tile = (f'<button class="tile t-{theme}" data-story="{E(sid)}" aria-label="{E(title)}: {E(sub)}">'
                f'<span class="tile-name">{E(title)}</span><span class="tile-sub">{E(sub)}</span></button>')
        (tiles_group if k == 0 else tiles_people).append(tile)
    templates = "".join(
        f'<template id="story-{E(sid)}" data-title="{E(title)}">{"".join(cards)}</template>' for sid, title, _, cards in stories
    )
    credit = _credit_html(t, credit_url, list(avatar_names), logo_svg, uid="a")
    made_credit = _credit_html(t, credit_url, list(avatar_names), logo_svg, uid="b")
    year = stats["year"]
    intro = t["intro"].format(total=_num(stats["total"], lang), people=stats["people"])
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="robots" content="noindex">
<meta name="generator" content="Rebobinado">
<title>{E(g["title"])} · {year}</title>
<style>{css}</style>
</head>
<body>
<main class="home">
  <header class="home-head">
    <p class="eyebrow">{E(t["your_year"].format(year=year))}</p>
    <h1>{E(g["title"])}<span>{year}</span></h1>
    <p class="intro">{E(intro)}</p>
  </header>
  <h2>{t["group"]}</h2>
  <div class="grid solo">{"".join(tiles_group)}</div>
  <h2>{t["people"]}</h2>
  <div class="grid">{"".join(tiles_people)}</div>
  <p class="credit">{credit}</p>
</main>
<div id="player" class="player" role="dialog" aria-modal="true" aria-label="{E(g["title"])}" tabindex="-1" hidden>
  <div class="frame">
    <div class="progress" aria-hidden="true"></div>
    <p class="player-title"></p>
    <div class="controls">
      <button class="pause" type="button" aria-label="{t["pause"]}"><svg class="i-pause" viewBox="0 0 24 24" aria-hidden="true"><path d="M6 4h4v16H6zM14 4h4v16h-4z"/></svg><svg class="i-play" viewBox="0 0 24 24" aria-hidden="true"><path d="M7 4l13 8-13 8z"/></svg></button>
      <button class="close" type="button" aria-label="{t["close"]}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5.6 4.2 12 10.6l6.4-6.4 1.4 1.4-6.4 6.4 6.4 6.4-1.4 1.4-6.4-6.4-6.4 6.4-1.4-1.4 6.4-6.4-6.4-6.4z"/></svg></button>
    </div>
    <div class="stage"></div>
    <button class="tap prev" type="button" aria-label="{t["prev"]}"></button>
    <button class="tap next" type="button" aria-label="{t["next"]}"></button>
    <p class="made">{made_credit}</p>
    <p class="live" aria-live="polite" style="position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)"></p>
  </div>
</div>
{templates}
<script type="application/json" id="rb-labels">{labels}</script>
<script>{js}</script>
</body>
</html>
"""
