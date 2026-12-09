import copy
import re
import unittest

import helpers  # noqa: F401
from helpers import EXAMPLE_CHAT, EXAMPLE_HUMOR, load_json
from rebo.humor import HumorError, merge_defaults, slugify, validate
from rebo.parser import parse_file
from rebo.render import DEFAULT_CREDIT_URL, MAX_AVATARS, build_html
from rebo.stats import compute


class Base(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stats = compute(parse_file(EXAMPLE_CHAT), 2026)
        cls.humor = load_json(EXAMPLE_HUMOR)


class Validation(Base):
    def test_example_is_valid_without_warnings(self):
        self.assertEqual(validate(self.humor, self.stats), [])

    def errors(self, h):
        with self.assertRaises(HumorError) as cm:
            validate(h, self.stats)
        return "\n".join(cm.exception.errors)

    def test_unknown_author(self):
        h = copy.deepcopy(self.humor)
        h["people"][0]["author"] = "Alguien Que No Está"
        self.assertIn("no está en las estadísticas", self.errors(h))

    def test_missing_required(self):
        h = copy.deepcopy(self.humor)
        del h["group"]["title"]
        del h["people"][1]["character"]
        e = self.errors(h)
        self.assertIn("group.title", e)
        self.assertIn("people[1].character", e)

    def test_bad_big_day(self):
        h = copy.deepcopy(self.humor)
        h["group"]["big_days"][0]["date"] = "2026-02-30"
        self.assertIn("no es una fecha", self.errors(h))
        h["group"]["big_days"][0]["date"] = "2026-01-02"  # sin mensajes ese día
        self.assertIn("no hubo mensajes", self.errors(h))

    def test_wrong_version(self):
        h = copy.deepcopy(self.humor)
        h["version"] = 2
        self.assertIn("version", self.errors(h))

    def test_length_warnings(self):
        h = copy.deepcopy(self.humor)
        h["people"][0]["character"] = "x" * 200
        self.assertTrue(any("caracteres" in w for w in validate(h, self.stats)))

    def test_missing_people_is_warning(self):
        h = copy.deepcopy(self.humor)
        h["people"] = h["people"][:2]
        warnings = validate(h, self.stats)
        self.assertTrue(any("Sin humor" in w for w in warnings))
        merged = merge_defaults(h, self.stats)
        self.assertEqual(len(merged["people"]), 7)
        self.assertTrue(merged["people"][-1].get("_auto"))


class Render(Base):
    def test_page_structure(self):
        page = build_html(self.stats, self.humor)
        self.assertTrue(page.startswith("<!doctype html>"))
        self.assertIn('<html lang="es">', page)
        self.assertEqual(page.count('<template id="story-'), 8)  # grupo + 7 personas
        self.assertIn('id="story-grupo"', page)
        self.assertIn('id="story-iker"', page)
        self.assertIn("prefers-reduced-motion", page)

    def test_self_contained(self):
        page = build_html(self.stats, self.humor)
        # Sin recursos externos: ni scripts, ni hojas de estilo, ni fuentes.
        self.assertNotRegex(page, r'<script[^>]+src=')
        self.assertNotRegex(page, r'<link[^>]+stylesheet')
        self.assertNotIn("@import", page)
        self.assertNotIn("fonts.googleapis", page)
        urls = set(re.findall(r'https?://[^"\'\s<)]+', page))
        self.assertEqual(urls, {DEFAULT_CREDIT_URL, "http://www.w3.org/2000/svg"})

    def test_credit_url_configurable(self):
        page = build_html(self.stats, self.humor, credit_url="https://example.org/rebobinado")
        self.assertIn('class="credit-link" href="https://example.org/rebobinado"', page)
        self.assertIn("Hecho con", page)
        self.assertIn('aria-label="Rebobinado"', page)
        self.assertNotIn(DEFAULT_CREDIT_URL, page)

    def test_footer_shows_app_name_link_not_repo_url(self):
        page = build_html(self.stats, self.humor)
        # El nombre de la aplicación va como hipervínculo (lockup de marca), sin el repo
        self.assertIn('class="credit-link"', page)
        self.assertIn(f'href="{DEFAULT_CREDIT_URL}"', page)
        self.assertIn('class="heart"', page)
        self.assertNotIn(DEFAULT_CREDIT_URL.replace("https://", "") + "</a>", page)
        # El lockup oficial incluye el nombre como vectores, no como texto suelto
        self.assertIn("Hecho con", page)

    def test_footer_avatars(self):
        page = build_html(self.stats, self.humor)
        self.assertIn('class="avatars"', page)
        self.assertIn('class="brand"', page)  # lockup de marca por defecto
        self.assertIn('id="base-a"', page)    # ids únicos por copia del lockup
        self.assertIn('id="base-b"', page)
        # 7 personas en el ejemplo → 5 avatares visibles + "+2" (en .credit y .made)
        self.assertEqual(page.count('class="avatars"'), 2)
        self.assertEqual(page.count('class="avatar"'), MAX_AVATARS * 2)
        self.assertIn("+2", page)

    def test_footer_logo_custom_name_written(self):
        logo = '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="10"/></svg>'
        page = build_html(self.stats, self.humor, logo_svg=logo)
        self.assertIn(logo, page)
        # Sin lockup oficial: el logo va con el nombre escrito dentro del enlace
        self.assertIn('<span class="name">Rebobinado</span>', page)
        self.assertNotIn("Hecho con Rebobinado", page)

    def test_escaping(self):
        h = copy.deepcopy(self.humor)
        h["people"][0]["quote"] = '<script>alert("x")</script>'
        page = build_html(self.stats, h)
        self.assertNotIn('<script>alert', page)
        self.assertIn("&lt;script&gt;", page)

    def test_without_humor(self):
        page = build_html(self.stats, None)
        self.assertEqual(page.count('<template id="story-'), 8)

    def test_hidden_person(self):
        h = copy.deepcopy(self.humor)
        h["people"][0]["hidden"] = True
        page = build_html(self.stats, h)
        self.assertEqual(page.count('<template id="story-'), 7)

    def test_english(self):
        h = copy.deepcopy(self.humor)
        h["lang"] = "en"
        page = build_html(self.stats, h)
        self.assertIn('<html lang="en">', page)
        self.assertIn('id="story-group"', page)
        self.assertIn("Made with", page)
        self.assertIn('aria-label="Rebobinado"', page)

    def test_without_humor_uses_chat_language(self):
        stats = dict(self.stats, lang="en")
        page = build_html(stats, None)
        self.assertIn('<html lang="en">', page)
        self.assertIn("Made with", page)
        self.assertIn('aria-label="Rebobinado"', page)

    def test_slugs(self):
        self.assertEqual(slugify("María José"), "maria-jose")
        self.assertEqual(slugify("Íñigo"), "inigo")
        self.assertEqual(slugify("+34 600"), "34-600")
        self.assertEqual(slugify("🙂"), "persona")

    def test_duplicate_display_names_get_unique_ids(self):
        h = copy.deepcopy(self.humor)
        h["people"][0]["display_name"] = "Iker"
        page = build_html(self.stats, h)
        self.assertIn('id="story-iker"', page)
        self.assertIn('id="story-iker-2"', page)


if __name__ == "__main__":
    unittest.main()
