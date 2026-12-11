"""Check the workshop pin, numerical oracle and generated public route."""

from __future__ import annotations

import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree

import build_site
import v008_alpha2_precision_page as page
import verify_v008_alpha2_precision as verify
from verify_examples import ROOT


class PrecisionWorkshop(unittest.TestCase):
    def test_known_midpoints_have_exact_even_binary64_bits(self):
        sign = 1 << 63
        for left, right, bits in ((1, 2, 2), (2, 3, 2), (0, 1, 0),
                                  (-1, 0, sign), (-1, -2, sign | 2),
                                  (-3, -2, sign | 2), (-4, 4, 0), (-1, 3, 1)):
            with self.subTest(left=left, right=right):
                self.assertEqual(verify.even_midpoint_bits(left, right), bits)
                self.assertEqual(verify.even_midpoint_bits(right, left), bits)

    def test_rejects_drifted_pin_and_unpaired_or_noncanonical_files(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp) / "copy"
            shutil.copytree(verify.WORKSHOP, folder)
            verify.check_inventory(folder)
            pin = folder / "compiler-target.json"
            original = pin.read_bytes()
            data = json.loads(original)
            data["source_commit"] = data["source_commit"].replace("65dd", "71cc")
            pin.write_text(json.dumps(data) + "\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "pin drift"):
                verify.check_inventory(folder)
            pin.write_bytes(original)
            pair = folder / "tiny-midpoints.stdout"
            stdout = pair.read_bytes()
            pair.write_bytes(stdout.replace(b"\n", b"\r\n"))
            with self.assertRaisesRegex(ValueError, "noncanonical"):
                verify.check_inventory(folder)
            pair.unlink()
            with self.assertRaisesRegex(ValueError, "inventory drift"):
                verify.check_inventory(folder)

    def test_runtime_error_requires_status_no_stdout_and_correct_byte_range(self):
        p = verify.WORKSHOP / "diagnostics/rank.srp"
        start = p.read_bytes().index(b"1.25")
        payload = {"schema_version": 1, "span_encoding": "utf-8-bytes",
                   "code": "E0034", "primary": {"span": [start, start + 4]}}
        def report(code=1, out=b""):
            return subprocess.CompletedProcess([], code, out, json.dumps(payload).encode())
        verify.require_runtime_error(report(), p, "1.25", "E0034")
        with self.assertRaisesRegex(ValueError, "transactional empty stdout"):
            verify.require_runtime_error(report(out=b"queued\n"), p, "1.25", "E0034")
        payload["primary"]["span"][0] += 1
        with self.assertRaisesRegex(ValueError, "expected diagnostic span"):
            verify.require_runtime_error(report(), p, "1.25", "E0034")

    def test_unverified_archive_cannot_authorize_an_executable(self):
        with tempfile.TemporaryDirectory() as temp:
            p = Path(temp) / "mismatched"
            p.write_bytes(b"wrong")
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                verify.verify_identity(p, p, None)
            with self.assertRaisesRegex(ValueError, "supply an official archive"):
                verify.verify_identity(p, None, None)

    def test_public_route_is_discoverable_and_does_not_relabel_numbered_course(self):
        with tempfile.TemporaryDirectory() as temp:
            out = Path(temp)
            self.assertEqual(build_site.build(out), 60)
            self.assertEqual(len(list(out.rglob("index.html"))), 99)
            front = (out / "index.html").read_text(encoding="utf-8")
            self.assertIn(f'href="{page.INDEX}"', front)
            self.assertIn("Scarp v0.0.6-alpha.20", front)
            html = (out / page.INDEX).read_text(encoding="utf-8")
            for name in verify.PROGRAMS:
                self.assertIn(f"scarp verify tutorials/v008-alpha2-precision/{name}.srp", html)
            self.assertIn(verify.PIN, html)
            self.assertIn('lang="hi"', html)
            self.assertIn("does not run the language", html)
            sitemap = ElementTree.parse(out / "sitemap.xml")
            paths = {el.text for el in sitemap.iter()
                     if el.tag == "{http://www.sitemaps.org/schemas/sitemap/0.9}loc"}
            self.assertIn(build_site.PUBLIC_SITE + page.INDEX.removesuffix("index.html"), paths)
            self.assertEqual(len(paths), 99)

    def test_ci_and_historical_pin_are_not_interchanged(self):
        text = (ROOT / ".github/workflows/v008-alpha2-precision.yml").read_text(encoding="utf-8")
        self.assertIn("ref: " + verify.PIN, text)
        for runner in ("ubuntu-latest", "windows-latest", "macos-15"):
            self.assertIn(runner, text)
        self.assertNotIn("contents: write", text)
        self.assertIn("python scripts/verify_examples.py --compiler .compiler-v008-alpha2-precision", text)
        self.assertIn("python scripts/verify_guided_labs.py --compiler .compiler-v008-alpha2-precision", text)
        self.assertNotIn("python scripts/verify_cli.py", text)
        legacy = json.loads((ROOT / "docs/compiler-target.json").read_bytes())
        self.assertEqual(legacy["version"], "0.0.6-alpha.20")


if __name__ == "__main__":
    unittest.main()
