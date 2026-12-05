import unittest

import helpers  # noqa: F401
from helpers import EXAMPLE_CHAT
from rebo.parser import parse_file, parse_text
from rebo.sample import build_sample, redact


class Sample(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.chat = parse_file(EXAMPLE_CHAT)

    def test_budget_is_respected(self):
        for budget in (2_000, 8_000, 20_000):
            text = build_sample(self.chat, 2026, budget=budget)
            self.assertLessEqual(len(text), budget + 1_500, budget)  # + cabeceras

    def test_everyone_appears(self):
        text = build_sample(self.chat, 2026, budget=8_000)
        for name in self.chat.authors:
            self.assertIn(f"] {name}: ", text)

    def test_no_media_or_other_years(self):
        text = build_sample(self.chat, 2026)
        self.assertNotIn("Multimedia omitido", text)
        self.assertNotIn("Se eliminó", text)
        self.assertNotIn("[2025-", text)

    def test_busiest_day_first(self):
        text = build_sample(self.chat, 2026)
        self.assertIn("## Día movido: 2026-09-19", text)

    def test_deterministic(self):
        self.assertEqual(build_sample(self.chat, 2026, budget=5000), build_sample(self.chat, 2026, budget=5000))

    def test_truncates_long_messages(self):
        chat = parse_text("1/3/26, 10:00 - A: " + "palabra " * 200 + "\n")
        text = build_sample(chat, 2026, max_len=100)
        line = next(l for l in text.splitlines() if l.startswith("["))
        self.assertLessEqual(len(line), 100 + 30)
        self.assertTrue(line.endswith("…"))

    def test_redaction(self):
        t = redact("llámame al +34 600 11 22 33 o a ana.ruiz@example.com, mira https://ejemplo.com/x?y=1")
        self.assertNotIn("600", t)
        self.assertNotIn("@", t)
        self.assertNotIn("https", t)
        self.assertIn("[teléfono]", t)
        self.assertIn("[email]", t)
        self.assertIn("[enlace]", t)
        self.assertEqual(redact("quedamos a las 21:30 el 14/11"), "quedamos a las 21:30 el 14/11")


if __name__ == "__main__":
    unittest.main()
