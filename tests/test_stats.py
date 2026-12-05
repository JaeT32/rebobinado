import unittest

import helpers  # noqa: F401
from helpers import EXAMPLE_CHAT, FIXTURES
from rebo.parser import parse_file, parse_text
from rebo.stats import EMOJI, LAUGH, compute, default_year


class FixtureStats(unittest.TestCase):
    def setUp(self):
        self.s = compute(parse_file(FIXTURES / "android_es.txt"), 2026)
        self.p = {p["name"]: p for p in self.s["persons"]}

    def test_year_filter_excludes_2025_and_system(self):
        # 9 mensajes de personas en 2026 (los avisos y lo de 2025 no cuentan)
        self.assertEqual(self.s["total"], 9)
        self.assertEqual(self.s["people"], 3)
        self.assertEqual(sum(self.s["by_month"]), 9)

    def test_per_person(self):
        ana = self.p["Ana Ruiz"]
        self.assertEqual(ana["messages"], 3)
        self.assertEqual(ana["rank"], 1)
        self.assertEqual(ana["media"], 1)  # la foto adjunta
        self.assertEqual(ana["night"], 2)  # 0:01 y 0:03
        self.assertEqual(self.p["Carlos"]["deleted"], 1)
        self.assertEqual(self.p["Carlos"]["edited"], 1)
        self.assertEqual(self.p["Bea"]["laughs"], 1)

    def test_first_of_day(self):
        self.assertEqual(self.p["Ana Ruiz"]["first_of_day"], 1)   # 1 de enero
        self.assertEqual(self.p["Carlos"]["first_of_day"], 1)     # 2 de enero
        self.assertEqual(self.p["Bea"]["first_of_day"], 1)        # 13 de febrero
        self.assertEqual(self.s["active_days"], 3)

    def test_distributions(self):
        self.assertEqual(len(self.s["by_hour"]), 24)
        self.assertEqual(len(self.s["by_weekday"]), 7)
        self.assertEqual(self.s["by_hour"][0], 4)
        # 1/1/2026 fue jueves (weekday 3)
        self.assertEqual(self.s["by_weekday"][3], 4)
        self.assertEqual(self.s["top_days"][0]["date"], "2026-01-01")

    def test_emojis(self):
        self.assertEqual(self.s["top_emojis"][0], ("🎉", 2))

    def test_avg_length_only_text(self):
        ana = self.p["Ana Ruiz"]
        # textos: «Feliz año!! 🎉🎉» y el multilínea; la foto no cuenta
        expected = (len("Feliz año!! 🎉🎉") + len("Primera línea\nsegunda línea\ntercera línea")) / 2
        self.assertAlmostEqual(ana["avg_length"], round(expected, 1))

    def test_unknown_year(self):
        with self.assertRaises(ValueError) as cm:
            compute(parse_file(FIXTURES / "android_es.txt"), 2019)
        self.assertIn("2026", str(cm.exception))

    def test_default_year_is_last(self):
        self.assertEqual(default_year(parse_file(FIXTURES / "android_es.txt")), 2026)


class Language(unittest.TestCase):
    def test_guess(self):
        self.assertEqual(compute(parse_file(FIXTURES / "android_es.txt"))["lang"], "es")
        chat = parse_text("1/3/26, 10:00 - A: see you at the bar, I was just leaving\n"
                          "1/3/26, 10:01 - B: this is the best plan and you know it\n")
        self.assertEqual(compute(chat)["lang"], "en")


class Streaks(unittest.TestCase):
    def test_streak_and_silence(self):
        chat = parse_text("1/3/26, 10:00 - A: a\n2/3/26, 10:00 - A: b\n3/3/26, 10:00 - B: c\n"
                          "10/3/26, 10:00 - A: d\n")
        s = compute(chat, 2026)
        self.assertEqual(s["longest_streak"], 3)
        self.assertEqual(s["longest_silence"], 6)


class Regexes(unittest.TestCase):
    def test_laughs(self):
        for t in ["jajaja", "JAJAJ", "jsjsjs", "jeje", "hahaha", "xD", "lol", "jajajaja!!"]:
            self.assertTrue(LAUGH.search(t), t)
        for t in ["Jesús", "jijona", "ojalá", "hola", "joder"]:
            self.assertFalse(LAUGH.search(t), t)

    def test_emoji_sequences(self):
        self.assertEqual(EMOJI.findall("🏃‍♀️ ok 👍🏽 🇪🇸"), ["🏃‍♀️", "👍🏽", "🇪🇸"])


class ExampleStats(unittest.TestCase):
    def test_example_matches_story(self):
        s = compute(parse_file(EXAMPLE_CHAT))
        self.assertEqual(s["year"], 2026)
        self.assertEqual(s["people"], 7)
        self.assertEqual(s["top_days"][0]["date"], "2026-09-19")  # la barbacoa
        rec = {r["id"]: r["winner"] for r in s["records"]}
        self.assertEqual(rec["night_owl"], "Dani")
        self.assertEqual(rec["laughs"], "Oihane")
        words = [w for w, _ in s["top_words"][:10]]
        for w in ("excel", "gertrudis", "barbacoa", "saliendo"):
            self.assertIn(w, words)


if __name__ == "__main__":
    unittest.main()
