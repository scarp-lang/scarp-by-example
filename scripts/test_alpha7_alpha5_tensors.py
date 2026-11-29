"""Offline regression tests for Scarp alpha.5 workshop provenance and execution gates."""

import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from verify_alpha7_alpha5_tensors import (
    FOLDER, INVALID, NATIVE, ORIGINAL, PIN, PROGRAMS, UPSTREAM,
    check_inventory, expect_diagnostic, expect_success, git_blob,
)


class Alpha5WorkshopTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="alpha5-workshop-tests-")
        self.addCleanup(self.temporary.cleanup)
        self.folder = Path(self.temporary.name) / "workshop"
        shutil.copytree(FOLDER, self.folder)

    def test_unmodified_workshop_is_complete(self):
        check_inventory(FOLDER)
        self.assertEqual(len(PROGRAMS), 5)
        self.assertEqual(len(INVALID), 5)
        self.assertEqual(len(UPSTREAM), 7)
        self.assertEqual(len(ORIGINAL), 2)
        self.assertEqual(NATIVE, "native_linux_exit.srp")
        self.assertEqual(len(PIN), 40)

    def test_upstream_source_mutation_is_rejected(self):
        target = self.folder / "tensor_learning.srp"
        target.write_bytes(target.read_bytes().replace(b"matmul", b"matmull", 1))
        with self.assertRaisesRegex(ValueError, "upstream blob mismatch"):
            check_inventory(self.folder)

    def test_upstream_stdout_mutation_is_rejected(self):
        target = self.folder / "tensor_or_network.stdout"
        target.write_bytes(b"false true false true\n")
        with self.assertRaisesRegex(ValueError, "upstream blob mismatch"):
            check_inventory(self.folder)

    def test_extra_source_is_rejected(self):
        (self.folder / "untracked.srp").write_bytes(b"print(1);\n")
        with self.assertRaisesRegex(ValueError, "inventory mismatch"):
            check_inventory(self.folder)

    def test_missing_stdout_is_rejected(self):
        (self.folder / "tensor_shapes.stdout").unlink()
        with self.assertRaisesRegex(ValueError, "inventory mismatch"):
            check_inventory(self.folder)

    def test_crlf_in_original_exercise_is_rejected(self):
        path = self.folder / "integer_widths.stdout"
        path.write_bytes(b"2 18446744073709551615\r\n")
        with self.assertRaisesRegex(ValueError, "expected UTF-8 LF"):
            check_inventory(self.folder)

    def test_missing_final_newline_is_rejected(self):
        (self.folder / "tensor_shapes.srp").write_bytes(b"print(1);")
        with self.assertRaisesRegex(ValueError, "expected UTF-8 LF"):
            check_inventory(self.folder)

    def test_wrong_version_pin_is_rejected(self):
        path = self.folder / "compiler-target.json"
        manifest = json.loads(path.read_text(encoding="utf-8"))
        manifest["source_commit"] = "0" * 40
        path.write_text(json.dumps(manifest), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "unexpected compiler release manifest"):
            check_inventory(self.folder)

    def test_manifest_extra_entry_is_rejected(self):
        path = self.folder / "compiler-target.json"
        manifest = json.loads(path.read_text(encoding="utf-8"))
        manifest["unknown"] = "silently drifting metadata"
        path.write_text(json.dumps(manifest), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "unexpected compiler release manifest"):
            check_inventory(self.folder)

    def test_symlink_is_rejected(self):
        target = self.folder / "link.tmp"
        try:
            target.symlink_to(self.folder / "tensor_shapes.srp")
        except (OSError, NotImplementedError):
            self.skipTest("symlink creation not supported on this system")
        with self.assertRaisesRegex(ValueError, "symlink not accepted"):
            check_inventory(self.folder)

    def test_git_blob_hash_includes_length_and_header(self):
        self.assertEqual(git_blob(b"hello\n"), "ce013625030ba8dba906f756967f9e9ca394464a")
        self.assertNotEqual(git_blob(b"hello"), git_blob(b"hello\n"))

    def test_exact_success_rejects_noise_and_wrong_exit(self):
        expect_success(subprocess.CompletedProcess([], 0, b"right\n", b""),
                       b"right\n", "success")
        bad = (
            subprocess.CompletedProcess([], 0, b"wrong\n", b""),
            subprocess.CompletedProcess([], 0, b"right\n", b"warning"),
            subprocess.CompletedProcess([], 1, b"right\n", b""),
        )
        for result in bad:
            with self.subTest(result=result), self.assertRaises(ValueError):
                expect_success(result, b"right\n", "negative")

    def test_diagnostic_has_structured_code(self):
        good = json.dumps({"schema_version": 1, "code": "E0015"}).encode()
        self.assertEqual(
            expect_diagnostic(subprocess.CompletedProcess([], 1, b"", good), "diag"),
            "E0015",
        )
        invalid = (
            subprocess.CompletedProcess([], 0, b"", good),
            subprocess.CompletedProcess([], 1, b"leaked", good),
            subprocess.CompletedProcess([], 1, b"", b"unstructured"),
            subprocess.CompletedProcess([], 1, b"", b'{"schema_version":2,"code":"E0015"}'),
            subprocess.CompletedProcess([], 1, b"", b'{"schema_version":1,"code":"INVALID"}'),
            subprocess.CompletedProcess([], 1, b"", b'[]'),
        )
        for result in invalid:
            with self.subTest(result=result), self.assertRaises(ValueError):
                expect_diagnostic(result, "bad diagnostic")


if __name__ == "__main__":
    unittest.main()
