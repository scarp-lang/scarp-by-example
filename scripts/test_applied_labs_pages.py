"""Exercise the minimal guide renderer and its exact applied-lab site routes."""

from __future__ import annotations

import posixpath
import unittest
from pathlib import Path

import applied_labs_pages as pages
from verify_applied_labs import LabFailure

ROOT = Path(__file__).resolve().parents[1]


def relative(page: str, target: str) -> str:
    return posixpath.relpath(target, posixpath.dirname(page))


def shell(page: str, title: str, description: str, main: str, layout: str) -> str:
    return main


def resolve(target: str) -> str | None:
    return {"rules.md": "routes/rules.html", "example.srp": "files/example.srp"}.get(target)


class GuideMarkupTests(unittest.TestCase):
    def test_raw_html_is_display_text_in_paragraphs_and_fences(self) -> None:
        document = pages.blocks(
            ["<details open>", "", "```text", "<b>input</b>", "&", "```"], resolve
        )
        self.assertIn("<p>&lt;details open&gt;</p>", document)
        self.assertIn("<code>&lt;b&gt;input&lt;/b&gt;\n&amp;</code>", document)
        self.assertNotIn("<details open>", document)

    def test_code_strong_and_local_links_do_not_interpret_label_markup(self) -> None:
        rendered = pages.inline("Use `<T>` and **only then** read [<rules>](rules.md).", resolve)
        self.assertIn("<code>&lt;T&gt;</code>", rendered)
        self.assertIn("<strong>only then</strong>", rendered)
        self.assertIn('<a href="routes/rules.html">&lt;rules&gt;</a>', rendered)

    def test_unknown_file_paths_are_never_turned_into_links(self) -> None:
        for path in ("other.srp", "../../README.md", "https://example.org", "data:text/plain"):
            with self.subTest(path=path):
                with self.assertRaisesRegex(LabFailure, "Unverified guide link"):
                    pages.inline(f"[unknown]({path})", resolve)

    def test_numeric_restart_preserves_list_marker(self) -> None:
        rendered = pages.blocks(["1. Start", "", "2. Next", "3. Last"], resolve)
        self.assertIn("<ol>\n<li>Start</li>\n</ol>", rendered)
        self.assertIn('<ol start="2">\n<li>Next</li>\n<li>Last</li>\n</ol>', rendered)

    def test_fences_fail_closed_after_unknown_or_unclosed_type(self) -> None:
        for data in (["```text", "never closed"], ["```unknown", "```"]):
            with self.subTest(data=data):
                with self.assertRaises(LabFailure):
                    pages.blocks(data, resolve)


class AppliedLabPageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.labs = pages.read_labs(ROOT)
        cls.receipts = next(lab for lab in cls.labs if lab.example.key == "receipt-rounding")

    def test_catalog_lists_each_language_without_a_javascript_dependency(self) -> None:
        html = pages.render_index(self.labs, shell, relative)
        for lab in self.labs:
            with self.subTest(lab=lab.example.key):
                self.assertIn(f'href="{lab.example.key}/index.html"', html)
                self.assertIn(f'href="{lab.example.key}/hi/index.html" lang="hi"', html)
        self.assertIn(pages.RELEASE, html)
        self.assertIn("data-project-filter hidden", html)
        self.assertIn('applied-project-filter.js" defer', html)
        self.assertEqual(html.count("data-project-id="), len(self.labs))
        self.assertNotIn("<form", html)

    def test_hindi_guide_preserves_navigation_and_distinct_file_assets(self) -> None:
        html = pages.render_lab(self.receipts, self.receipts.hindi, shell, relative)
        self.assertIn('<article lang="hi"', html)
        self.assertIn('href="../index.html" lang="en" hreflang="en"', html)
        self.assertIn('href="../../index.html"', html)
        for path in self.receipts.members():
            with self.subTest(path=path):
                self.assertIn(f'href="../files/{path}" download', html)
        self.assertIn("0.04", html)
        self.assertNotIn("../../../tutorials", html)

    def test_each_lab_has_unique_paths_and_reciprocal_language_links(self) -> None:
        generated = {pages.INDEX}
        for lab in self.labs:
            for guide, alternate in ((lab.english, "hi"), (lab.hindi, "en")):
                with self.subTest(lab=lab.example.key, language=guide.language):
                    route = lab.page(guide.language)
                    self.assertNotIn(route, generated)
                    generated.add(route)
                    html = pages.render_lab(lab, guide, shell, relative)
                    href = relative(route, lab.page(alternate))
                    self.assertIn(f'href="{href}" lang="{alternate}" hreflang="{alternate}"', html)
            for member in lab.members():
                with self.subTest(member=member):
                    asset = lab.download(member)
                    self.assertNotIn(asset, generated)
                    generated.add(asset)


if __name__ == "__main__":
    unittest.main()
