import io
import unittest
import zipfile
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory

import helpers  # noqa: F401
from helpers import FIXTURES
from rebo.parser import parse_file, parse_text


def kinds(chat):
    return [(m.author, m.kind) for m in chat.messages]


class AndroidSpanish(unittest.TestCase):
    def setUp(self):
        self.chat = parse_file(FIXTURES / "android_es.txt")

    def test_dates_are_day_month(self):
        self.assertEqual(self.chat.date_order, "dmy")
        self.assertEqual(self.chat.messages[3].dt, datetime(2026, 1, 1, 0, 1))
        self.assertEqual(self.chat.messages[-1].dt, datetime(2026, 2, 13, 13, 7))

    def test_system_messages_have_no_author(self):
        system = [m.text for m in self.chat.messages if m.kind == "system"]
        self.assertEqual(len(system), 4)
        self.assertTrue(all(m.author is None for m in self.chat.messages if m.kind == "system"))
        # Un aviso con «: » dentro de comillas no debe tomarse como autor.
        self.assertIn('Ana Ruiz creó el grupo "Pruebas: el grupo"', system)

    def test_multiline(self):
        m = self.chat.messages[5]
        self.assertEqual(m.text, "Primera línea\nsegunda línea\ntercera línea")
        self.assertEqual(m.raw_lines, 3)

    def test_kinds(self):
        by_text = {m.text.split("\n")[0][:20]: m.kind for m in self.chat.messages}
        self.assertEqual(by_text["<Multimedia omitido>"], "media")
        self.assertEqual(by_text["Se eliminó este mens"], "deleted")
        self.assertEqual(by_text["ENCUESTA:"], "poll")
        self.assertEqual(by_text["ubicación: https://m"], "location")
        self.assertEqual(by_text["IMG-20260213-WA0001."], "image")

    def test_edited_flag_and_cleanup(self):
        m = next(m for m in self.chat.messages if m.edited)
        self.assertEqual(m.text, "Buenos días 😂")
        self.assertEqual(m.kind, "text")

    def test_authors(self):
        self.assertEqual(set(self.chat.authors), {"Ana Ruiz", "Bea", "Carlos"})


class AndroidEnglish12h(unittest.TestCase):
    def setUp(self):
        self.chat = parse_file(FIXTURES / "android_en_12h.txt")

    def test_month_first_and_ampm(self):
        self.assertEqual(self.chat.date_order, "mdy")
        texts = {m.text.split("\n")[0]: m.dt for m in self.chat.messages}
        self.assertEqual(texts["hey all"], datetime(2026, 1, 2, 9, 6))
        self.assertEqual(texts["hahaha ok"], datetime(2026, 1, 13, 23, 59))
        self.assertEqual(texts["midnight!"], datetime(2026, 1, 14, 0, 0))  # 12:00 AM

    def test_kinds(self):
        self.assertEqual(kinds(self.chat), [
            (None, "system"), ("Dan", "text"), ("Eve", "media"), ("Eve", "deleted"),
            ("Dan", "text"), ("Eve", "text"), (None, "system"),
        ])
        self.assertTrue(self.chat.messages[5].edited)


class IOSSpanish(unittest.TestCase):
    def setUp(self):
        self.chat = parse_file(FIXTURES / "ios_es.txt")

    def test_brackets_seconds_and_group_name(self):
        self.assertEqual(self.chat.messages[2].dt, datetime(2026, 1, 1, 10, 1, 10))
        self.assertEqual(self.chat.name, "Cuadrilla Test")
        self.assertNotIn("Cuadrilla Test", self.chat.authors)

    def test_kinds(self):
        self.assertEqual(kinds(self.chat), [
            (None, "system"), (None, "system"), ("Ana", "text"), ("Bea", "image"), ("Bea", "audio"),
            ("Bea", "sticker"), ("Carlos", "deleted"), ("Carlos", "text"), ("Ana", "image"),
            (None, "system"), ("Dani", "text"),
        ])

    def test_invisible_marks_removed(self):
        self.assertFalse(any("‎" in m.text for m in self.chat.messages))


class IOSEnglish12h(unittest.TestCase):
    def test_parse(self):
        chat = parse_file(FIXTURES / "ios_en_12h.txt")
        self.assertEqual(chat.date_order, "mdy")
        self.assertEqual(chat.name, "Weekend Crew")
        self.assertEqual(chat.messages[1].dt, datetime(2026, 1, 5, 21, 1))
        self.assertEqual(chat.messages[4].dt, datetime(2026, 1, 13, 0, 30))  # 12:30 AM
        self.assertEqual([m.kind for m in chat.messages],
                         ["system", "text", "image", "deleted", "text", "video", "text"])
        # «added» en un mensaje normal de una persona no es un aviso del sistema
        self.assertEqual(chat.messages[-1].author, "Gus")


class SpanishAmPm(unittest.TestCase):
    def test_a_m_p_m(self):
        chat = parse_file(FIXTURES / "android_es_ampm.txt")
        self.assertEqual(chat.messages[0].dt, datetime(2026, 2, 3, 22, 10))
        self.assertEqual(chat.messages[1].dt, datetime(2026, 2, 3, 0, 5))
        self.assertEqual(chat.messages[2].kind, "media")


class WhatsAppWeb(unittest.TestCase):
    """Exportación de WhatsApp Web: <Grupo>.zip con chat.txt y chat.md dentro.

    Las fixtures son inventadas, pero reproducen la estructura del .zip que
    descarga WhatsApp Web y la gramática de línea documentada (ver
    docs/export-whatsapp-web.md).
    """

    def test_web_es(self):
        chat = parse_file(FIXTURES / "web_es.txt")
        self.assertEqual(chat.date_order, "dmy")
        self.assertEqual(len(chat.messages), 9)
        self.assertEqual(set(chat.authors), {"Ana Ruiz", "Bea", "Carlos"})
        # Los tres avisos del sistema van sin autor.
        self.assertEqual([m.kind for m in chat.messages if m.author is None],
                         ["system", "system", "system"])
        self.assertEqual(chat.messages[4].text, "Primer mensaje\nen dos líneas")
        self.assertEqual(chat.messages[4].raw_lines, 2)
        self.assertEqual(chat.messages[5].kind, "media")
        self.assertEqual(chat.messages[6].kind, "deleted")
        self.assertEqual(chat.messages[7].kind, "image")

    def test_web_en_12h(self):
        chat = parse_file(FIXTURES / "web_en.txt")
        self.assertEqual(chat.date_order, "mdy")
        self.assertEqual(len(chat.messages), 7)
        self.assertEqual(chat.messages[3].text, "First message\nacross two lines")
        self.assertEqual(chat.messages[4].kind, "media")
        self.assertEqual(chat.messages[5].kind, "deleted")
        self.assertEqual(chat.messages[6].kind, "image")

    def test_web_zip_keeps_group_name(self):
        # El .zip de WhatsApp Web se llama <Nombre del grupo>.zip y dentro hay
        # un chat.txt genérico; el nombre del grupo debe salir del .zip.
        data = (FIXTURES / "web_es.txt").read_bytes()
        with TemporaryDirectory() as d:
            z = Path(d) / "Cuadrilla Web.zip"
            with zipfile.ZipFile(z, "w") as zf:
                zf.writestr("chat.txt", data)
                zf.writestr("chat.md", "# Cuadrilla Web\n")
            chat = parse_file(z)
        self.assertEqual(chat.name, "Cuadrilla Web")
        self.assertEqual(len(chat.messages), 9)


class Robustness(unittest.TestCase):
    def test_zip_export(self):
        data = (FIXTURES / "ios_es.txt").read_bytes()
        with TemporaryDirectory() as d:
            z = Path(d) / "WhatsApp Chat - Cuadrilla Test.zip"
            with zipfile.ZipFile(z, "w") as zf:
                zf.writestr("_chat.txt", data)
                zf.writestr("00000012-PHOTO-2026-03-15-22-12-00.jpg", b"\xff\xd8")
            chat = parse_file(z)
        self.assertEqual(len(chat.messages), 11)
        self.assertEqual(chat.name, "Cuadrilla Test")

    def test_zip_without_txt(self):
        with TemporaryDirectory() as d:
            z = Path(d) / "x.zip"
            with zipfile.ZipFile(z, "w") as zf:
                zf.writestr("foto.jpg", b"x")
            with self.assertRaises(ValueError):
                parse_file(z)

    def test_not_a_chat(self):
        with self.assertRaises(ValueError):
            parse_text("hola\nesto no es un chat\n")

    def test_ambiguous_dates_default_to_day_month(self):
        chat = parse_text("1/2/26, 10:00 - A: uno\n3/2/26, 10:00 - B: dos\n")
        self.assertEqual(chat.messages[0].dt, datetime(2026, 2, 1, 10, 0))

    def test_ambiguous_dates_use_order(self):
        # Solo con mes/día la secuencia queda ordenada: 1 ene, 2 ene, 1 feb.
        chat = parse_text("1/1/26, 10:00 - A: a\n1/2/26, 10:00 - A: b\n2/1/26, 10:00 - A: c\n")
        self.assertEqual(chat.date_order, "mdy")

    def test_line_that_looks_like_date_inside_message(self):
        chat = parse_text("1/3/26, 10:00 - A: quedamos\n31/02/26, 10:00 no es fecha\n")
        self.assertEqual(len(chat.messages), 1)
        self.assertIn("no es fecha", chat.messages[0].text)

    def test_utf16_and_bom(self):
        with TemporaryDirectory() as d:
            p = Path(d) / "c.txt"
            p.write_bytes("﻿1/3/26, 10:00 - Ñoño: hola".encode("utf-16"))
            chat = parse_file(p)
        self.assertEqual(chat.messages[0].author, "Ñoño")

    def test_merge(self):
        with TemporaryDirectory() as d:
            p = Path(d) / "c.txt"
            p.write_text("1/3/26, 10:00 - +34 600 11 22 33: hola\n1/3/26, 10:01 - Ana: soy yo\n", encoding="utf-8")
            chat = parse_file(p, merge={"+34 600 11 22 33": "Ana"})
        self.assertEqual(chat.authors, ["Ana"])

    def test_dotted_dates_and_four_digit_year(self):
        chat = parse_text("14.03.2026, 22:10 - A: hola\n")
        self.assertEqual(chat.messages[0].dt, datetime(2026, 3, 14, 22, 10))


class ExampleChat(unittest.TestCase):
    def test_example_parses(self):
        chat = parse_file(helpers.EXAMPLE_CHAT)
        self.assertEqual(len(chat.authors), 7)
        self.assertGreater(len(chat.messages), 400)
        self.assertTrue(any(m.dt.year == 2025 for m in chat.messages))


if __name__ == "__main__":
    unittest.main()
