"""Contactos sin nombre: el número de teléfono de un autor no debe salir nunca del ordenador."""
import contextlib
import io
import json
import re
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import helpers  # noqa: F401
from helpers import FIXTURES, SCRIPTS
from rebo import launcher
from rebo.contacts import anonymize, is_phone, load_chat, phone_pattern, unnamed_notice
from rebo.parser import parse_text
from test_agents import fake_bin, run_main

import importlib.util

_spec = importlib.util.spec_from_file_location("rebobinado_cli", SCRIPTS / "rebobinado.py")
cli = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cli)

# Exportaciones inventadas, con los números (inventados) de sus autores sin nombre.
CASES = {
    "android_es_telefonos.txt": ("es", ["+34 611 22 33 44", "+34 622 33 44 55"]),
    "android_en_telefonos.txt": ("en", ["+44 7700 900456"]),
    "ios_es_telefonos.txt": ("es", ["+34 633 44 55 66"]),
    "ios_en_telefonos.txt": ("en", ["+1 (555) 010-0199", "+44 7700 900123"]),
}
NUMBERISH = re.compile(r"\+?\d[\d\s().\-]*\d")


def leaks(text: str, phones: list[str]) -> list[str]:
    """Trozos de texto con 6 o más dígitos seguidos de alguno de los números."""
    found = []
    for run in NUMBERISH.findall(text):
        d = re.sub(r"\D", "", run)
        for phone in phones:
            p = re.sub(r"\D", "", phone)
            if any(p[i:i + 6] in d for i in range(len(p) - 5)):
                found.append(run)
    return found


def quiet(fn, *args):
    with contextlib.redirect_stdout(io.StringIO()) as out:
        code = fn(*args)
    return code, out.getvalue()


class PhoneAuthors(unittest.TestCase):
    def test_is_phone(self):
        for a in ("+34 600 11 22 33", "+1 (555) 010-0199", "+44 7700 900123", "600112233"):
            self.assertTrue(is_phone(a), a)
        for a in ("Ana", "Ana 2", "Contacto 1", "007", "~ Pepe", None, ""):
            self.assertFalse(is_phone(a), a)

    def test_pattern_formats(self):
        rx = phone_pattern("+34 611 22 33 44")
        for t in ("+34 611 22 33 44", "+34611223344", "34611223344", "0034 611 223 344",
                  "611-22-33-44", "611 22 33 44", "611.22.33.44", "(611) 22 33 44", "@34611223344"):
            self.assertRegex(t, rx, t)
            self.assertEqual(rx.sub("X", t), "X", t)
        for t in ("1611223344", "6112233445", "611 22 33 45", "21:30", "2026-01-02"):
            self.assertIsNone(rx.fullmatch(t), t)
        rx = phone_pattern("+44 7700 900123")
        for t in ("07700 900123", "+44 (0) 7700 900123", "447700900123"):
            self.assertEqual(rx.sub("X", t), "X", t)

    def test_aliases_ordered_by_messages_and_stable(self):
        text = ("2/1/26, 10:00 - +34 622 33 44 55: hola\n"
                "2/1/26, 10:01 - +34 611 22 33 44: uno\n"
                "2/1/26, 10:02 - +34 611 22 33 44: dos\n"
                "2/1/26, 10:03 - Ana: @34611223344 y @34622334455, venid\n")
        for _ in range(2):
            chat = parse_text(text)
            res = anonymize(chat, 2026, lang="es")
            self.assertEqual([i["alias"] for i in res.values()], ["Contacto 1", "Contacto 2"])
            self.assertEqual(chat.authors, ["Contacto 1", "Contacto 2", "Ana"])
            self.assertEqual(chat.messages[-1].text, "@Contacto 1 y @Contacto 2, venid")

    def test_alias_does_not_clash_with_real_names(self):
        chat = parse_text("2/1/26, 10:00 - Contacto 1: soy yo de verdad\n2/1/26, 10:01 - +34 611 22 33 44: hola\n")
        res = anonymize(chat, 2026, lang="es")
        self.assertEqual(list(res.values())[0]["alias"], "Contacto 2")

    def test_alias_option_names_and_merges(self):
        with TemporaryDirectory() as d:
            p = Path(d) / "c.txt"
            p.write_text("2/1/26, 10:00 - +34 611 22 33 44: hola\n2/1/26, 10:01 - +34 622 33 44 55: soy Ainara\n"
                         "2/1/26, 10:02 - Ana: hola @34622334455\n", encoding="utf-8")
            chat, _, res = load_chat(p, names={"Contacto 2": "Ainara"})
            self.assertEqual(set(chat.authors), {"Contacto 1", "Ainara", "Ana"})
            self.assertEqual(chat.messages[-1].text, "hola @Ainara")
            self.assertIn("Contacto 1", unnamed_notice(res))
            self.assertNotIn("Ainara", unnamed_notice(res))
            # --merge con el número sigue valiendo, y une con alguien que ya tiene nombre.
            chat, _, res = load_chat(p, merge={"+34 611 22 33 44": "Ana"})
            self.assertEqual(set(chat.authors), {"Ana", "Contacto 2"})
            # --exclude con el alias.
            chat, _, res = load_chat(p, exclude=["Contacto 1"])
            self.assertEqual(set(chat.authors), {"Contacto 2", "Ana"})
            self.assertNotIn("Contacto 1", unnamed_notice(res))

    def test_no_phones_no_notice(self):
        chat, _, res = load_chat(FIXTURES / "android_es.txt")
        self.assertEqual(res, {})
        self.assertEqual(unnamed_notice(res), "")


class NoPhoneLeaves(unittest.TestCase):
    """Con exportaciones inventadas (Android e iOS, es y en): ni stats.json, ni muestra.txt,
    ni el prompt, ni la página contienen los números."""

    def test_skill_flow(self):
        for name, (lang, phones) in CASES.items():
            with self.subTest(name), TemporaryDirectory() as d:
                chat = FIXTURES / name
                raw = chat.read_text(encoding="utf-8")
                self.assertTrue(leaks(raw, phones), "el fixture debería tener los números")
                code, out = quiet(cli.main, ["prepare", str(chat), "--out", d])
                self.assertEqual(code, 0, out)
                label = "Contacto" if lang == "es" else "Contact"
                self.assertIn(f"{label} 1", out)
                self.assertIn("--alias", out)
                stats = json.loads((Path(d) / "stats.json").read_text(encoding="utf-8"))
                self.assertIn(f"{label} 1", [p["name"] for p in stats["persons"]])
                code, built = quiet(cli.main, ["build", "--out", d, "--html", str(Path(d) / "p.html")])
                self.assertEqual(code, 0, built)
                outputs = {
                    "salida": out,
                    "stats.json": (Path(d) / "stats.json").read_text(encoding="utf-8"),
                    "muestra.txt": (Path(d) / "muestra.txt").read_text(encoding="utf-8"),
                    "prompt": launcher.build_prompt(Path(d), inline=True),
                    "html": (Path(d) / "p.html").read_text(encoding="utf-8"),
                }
                self.assertIn(f"{label} 1", outputs["html"])
                for what, text in outputs.items():
                    self.assertEqual(leaks(text, phones), [], f"{name}: número en {what}")

    def test_launcher(self):
        # Agente falso que lee stats.json y pone un premio al primer contacto sin nombre.
        agent = """
import json, sys
s = json.load(open("stats.json", encoding="utf-8"))
who = [p["name"] for p in s["persons"]]
json.dump({"version": 1, "lang": s["lang"], "group": {"title": "Grupo de prueba",
           "awards": [{"title": "Premio al misterio", "winner": who[0]}]},
           "people": [{"author": w, "character": "Personaje de " + w} for w in who]},
          open("humor.json", "w", encoding="utf-8"), ensure_ascii=False)
open("prompt.txt", "w", encoding="utf-8").write(max(sys.argv, key=len))
"""
        for name, (lang, phones) in CASES.items():
            with self.subTest(name), TemporaryDirectory() as d:
                fake_bin(Path(d), "claude", agent)
                o = Path(d) / "o"
                code, out = run_main([str(FIXTURES / name), "--agent", "claude", "--yes", "--no-open",
                                      "--out", str(o)], d)
                self.assertEqual(code, 0, out)
                self.assertIn("sin nombre", out)
                self.assertIn("./rebobinado CHAT --alias", out)
                html = next(o.glob("rebobinado-*.html")).read_text(encoding="utf-8")
                label = "Contacto" if lang == "es" else "Contact"
                self.assertIn(f"Personaje de {label} 1", html)
                for f in ("stats.json", "muestra.txt", "humor.json", "prompt.txt"):
                    self.assertEqual(leaks((o / f).read_text(encoding="utf-8"), phones), [], f"{name}: {f}")
                self.assertEqual(leaks(html, phones), [], f"{name}: html")
                self.assertEqual(leaks(out, phones), [], f"{name}: salida")

    def test_launcher_alias(self):
        with TemporaryDirectory() as d:
            o = Path(d) / "o"
            code, out = run_main([str(FIXTURES / "android_es_telefonos.txt"), "--no-agent", "--no-open",
                                  "--alias", "Contacto 1=Ainara", "--alias", "Contacto 2=Iker", "--out", str(o)], d)
            self.assertEqual(code, 0, out)
            self.assertNotIn("sin nombre", out)
            names = [p["name"] for p in json.loads((o / "stats.json").read_text(encoding="utf-8"))["persons"]]
            self.assertEqual(names, ["Ainara", "Ana Ruiz", "Iker"])


if __name__ == "__main__":
    unittest.main()
