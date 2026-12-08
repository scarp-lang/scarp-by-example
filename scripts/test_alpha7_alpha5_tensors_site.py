"""Release-pinned alpha.5 pages: byte-accurate source and complete site routes."""

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import alpha7_alpha5_tensors_page as alpha5
from build_site import EXPECTED_SITE_PAGES
from build_site import build, highlight_scarp, page_shell, rel
from test_alpha14_workshop_site import CodeText


class Alpha5WebsiteTests(unittest.TestCase):
    def test_inventory_and_route_allowlist(self):
        alpha5.validate()
        self.assertEqual(len(alpha5.PROGRAMS), 5)
        paths = [alpha5.lesson_path(name) for name in alpha5.PROGRAMS]
        self.assertEqual(len(set(paths)), 5)
        self.assertTrue(all(path.startswith("workshops/alpha7-alpha5-tensors/") for path in paths))
        self.assertNotIn(alpha5.INDEX, paths)
        self.assertNotIn(alpha5.NATIVE_PATH, paths)
        for name in ("../escape", "tensor_learning/../", "", "native_linux_exit"):
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, "unknown alpha.5"):
                alpha5.lesson_path(name)

    def test_exact_interpreter_source_and_output_fidelity(self):
        for name in alpha5.PROGRAMS:
            with self.subTest(name=name):
                markup = alpha5.render_example(name, page_shell, rel, highlight_scarp)
                for identifier, extension in (
                    ("scarp-code", ".srp"), ("scarp-output", ".stdout"),
                ):
                    reader = CodeText(identifier)
                    reader.feed(markup)
                    expected = (alpha5.FOLDER / (name + extension)).read_bytes().decode("utf-8")
                    self.assertEqual(reader.result(), expected)
                self.assertIn(alpha5.PIN, markup)
                self.assertIn(alpha5.RELEASE, markup)
                self.assertIn('lang="en"', markup)
                self.assertIn('lang="hi"', markup)
                self.assertIn("does not execute code in your browser", markup)
                self.assertIn(
                    f"scarp exec tutorials/alpha7-alpha5-tensors/{name}.srp", markup,
                )
                if name + ".srp" in alpha5.UPSTREAM:
                    self.assertIn(alpha5.ORIGIN + name + ".srp", markup)
                    self.assertIn(alpha5.ORIGIN + name + ".stdout", markup)
                else:
                    self.assertIn("Original Scarp by Example teaching exercise (MIT)", markup)
                    self.assertNotIn(alpha5.ORIGIN + name, markup)

    def test_native_route_has_source_not_fabricated_stdout(self):
        markup = alpha5.render_native(page_shell, rel, highlight_scarp)
        code = CodeText("scarp-code")
        code.feed(markup)
        self.assertEqual(code.result(), (alpha5.FOLDER / alpha5.NATIVE).read_text(encoding="utf-8"))
        self.assertIn('id="process-exit">45</code>', markup)
        self.assertIn("exit status", markup)
        self.assertIn("no stdout", markup)
        self.assertIn(alpha5.ORIGIN + alpha5.NATIVE, markup)
        self.assertNotIn('id="scarp-output"', markup)
        self.assertIn('lang="hi"', markup)

    def test_fail_closed_when_inventory_or_catalog_drifts(self):
        with patch.object(alpha5, "check_inventory", side_effect=ValueError("fixture tampered")):
            with self.assertRaisesRegex(ValueError, "fixture tampered"):
                alpha5.render_index(page_shell, rel)
            with self.assertRaisesRegex(ValueError, "fixture tampered"):
                alpha5.render_example("tensor_shapes", page_shell, rel, highlight_scarp)
            with self.assertRaisesRegex(ValueError, "fixture tampered"):
                alpha5.render_native(page_shell, rel, highlight_scarp)
        with patch.object(alpha5, "LESSONS", {"tensor_learning": ("only", "one", "two", "three")}):
            with self.assertRaisesRegex(ValueError, "inventories differ"):
                alpha5.validate()

    def test_real_generated_pages_links_sitemap_and_course_isolation(self):
        with tempfile.TemporaryDirectory(prefix="scarp-alpha5-site-") as temp:
            site = Path(temp)
            self.assertEqual(build(site), 61)
            routes = [alpha5.INDEX]
            routes.extend(alpha5.lesson_path(name) for name in alpha5.PROGRAMS)
            routes.append(alpha5.NATIVE_PATH)
            self.assertEqual(len(routes), len(set(routes)))
            self.assertEqual(len(routes), 7)
            self.assertEqual(len(list(site.rglob("index.html"))), EXPECTED_SITE_PAGES)
            home = (site / "index.html").read_text(encoding="utf-8")
            self.assertIn(f'href="{alpha5.INDEX}"', home)
            hub = (site / alpha5.INDEX).read_text(encoding="utf-8")
            self.assertEqual(hub.count('class="lab-card"'), 5)
            self.assertIn('lang="hi"', hub)
            sitemap = (site / "sitemap.xml").read_text(encoding="utf-8")
            for route in routes:
                with self.subTest(route=route):
                    self.assertTrue((site / route).is_file())
                    self.assertIn(
                        "https://scarp-lang.github.io/scarp-by-example/" +
                        route.removesuffix("index.html"), sitemap,
                    )
            for name in alpha5.PROGRAMS:
                self.assertIn(f'href="{name.replace("_", "-")}/index.html"', hub)
            self.assertIn('href="native-executable/index.html"', hub)
            indexed = json.loads((site / "search-index.json").read_text(encoding="utf-8"))
            self.assertEqual(len(indexed), 61)
            self.assertNotIn("alpha7-alpha5-tensors", json.dumps(indexed))


if __name__ == "__main__":
    unittest.main()
