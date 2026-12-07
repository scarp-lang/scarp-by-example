from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from verify_v008_safe_lookups import (
    LINUX_SHA256, PIN, VERSION, WORKSHOP, check_compiler, expect_diagnostic,
    fixtures, index_cases, map_cases,
)


class WorkshopTests(unittest.TestCase):
    def test_fixture_inventory(self):
        self.assertEqual(set(fixtures(WORKSHOP)), {"calibration", "playlist", "generic_lookup"})

    def test_rejects_orphan_tampered_pin_and_noncanonical_newlines(self):
        with tempfile.TemporaryDirectory() as root:
            folder = Path(root) / "workshop"
            shutil.copytree(WORKSHOP, folder)
            orphan = folder / "extra.stdout"
            orphan.write_bytes(b"extra\n")
            with self.assertRaisesRegex(ValueError, "inventory"):
                fixtures(folder)
            orphan.unlink()

            output = folder / "playlist.stdout"
            original = output.read_bytes()
            output.write_bytes(original.replace(b"\n", b"\r\n"))
            with self.assertRaisesRegex(ValueError, "UTF-8 and LF"):
                fixtures(folder)
            output.write_bytes(original)

            manifest = folder / "compiler-target.json"
            manifest.write_text(manifest.read_text().replace(PIN, "0" * 40))
            with self.assertRaisesRegex(ValueError, "release identity"):
                fixtures(folder)

    def test_source_pin_branch(self):
        ok = subprocess.CompletedProcess([], 0, f"scarp {VERSION}\n".encode(), b"")
        with patch("verify_v008_safe_lookups.subprocess.check_output", return_value=b"wrong\n"):
            with self.assertRaisesRegex(ValueError, "expected"):
                check_compiler(Path("scarp"), Path("source"))
        with (
            patch("verify_v008_safe_lookups.subprocess.check_output", return_value=PIN.encode()),
            patch("verify_v008_safe_lookups.invoke", return_value=ok),
        ):
            check_compiler(Path("scarp"), Path("source"))

    def test_linux_checksum_rejects_changed_binary(self):
        with tempfile.TemporaryDirectory() as root:
            compiler = Path(root) / "scarp"
            compiler.write_bytes(b"imposter")
            with self.assertRaisesRegex(ValueError, "checksum-pinned"):
                check_compiler(compiler, None)
            with patch("verify_v008_safe_lookups.hashlib.sha256") as sha:
                sha.return_value.hexdigest.return_value = LINUX_SHA256
                wrong = subprocess.CompletedProcess([], 0, b"scarp 0.0.7-alpha.5\n", b"")
                with patch("verify_v008_safe_lookups.invoke", return_value=wrong):
                    with self.assertRaisesRegex(ValueError, "version"):
                        check_compiler(compiler, None)

    def test_diagnostic_requires_exact_schema_code_status_and_empty_stdout(self):
        valid = b'{"schema_version":1,"code":"E0015"}\n'
        expect_diagnostic(subprocess.CompletedProcess([], 1, b"", valid), "E0015", "test")
        for rc, out, doc in (
            (0, b"", valid), (1, b"partial", valid),
            (1, b"", b'{"schema_version":2,"code":"E0015"}'),
            (1, b"", b'{"schema_version":1,"code":"E0024"}'),
        ):
            with self.subTest(rc=rc, out=out, doc=doc), self.assertRaises(ValueError):
                expect_diagnostic(subprocess.CompletedProcess([], rc, out, doc), "E0015", "test")

    def test_index_oracle_does_not_use_negative_python_indices(self):
        cases = list(index_cases())
        self.assertEqual(len(cases), 198)
        for kind in ("array", "list"):
            self.assertIn(f"assert({kind}_get([{kind}: 321], -1) == new option<integer>::None());", cases)
            self.assertIn(f"assert({kind}_get([{kind}: 321], 0) == new option<integer>::Some(321));", cases)
            self.assertIn(f"assert({kind}_get([{kind}: 321], 1) == new option<integer>::None());", cases)

    def test_map_oracle_preserves_falsy_and_non_ascii_values(self):
        cases = "\n".join(map_cases())
        self.assertEqual(len(cases.splitlines()), 18)
        self.assertIn("map_get([map: false: 0], false) == new option<integer>::Some(0)", cases)
        self.assertIn('0: ""], 0) == new option<string>::Some("")', cases)
        self.assertIn('"सेट") == new option<boolean>::Some(false)', cases)
        self.assertIn('"Ready") == new option<boolean>::None()', cases)


if __name__ == "__main__":
    unittest.main()
