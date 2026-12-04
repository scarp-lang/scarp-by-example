"""Unit tests for Scarp-first CLI smoke-check helpers (no compiler required)."""

import subprocess
import unittest
from pathlib import Path
from unittest.mock import patch

from verify_cli import CliSmokeError, invoke, main, require, scaffold_contract
from verify_examples import ROOT


class CliSmokeTests(unittest.TestCase):
    def output(self, code=0, stdout=b"", stderr=b""):
        return subprocess.CompletedProcess(["scarp"], code, stdout, stderr)

    def test_versioned_scaffolds_keep_case_and_format_separate(self):
        for version in ("0.0.6-alpha.14", "0.0.6-alpha.19"):
            with self.subTest(version=version):
                name, valid, invalid = scaffold_contract(version)
                self.assertEqual(name, "Scarp.project")
                self.assertEqual(valid, b"scarp-project: 1\nname: first-project\nentry: src/main.srp\n")
                self.assertEqual(invalid, valid.replace(b"src/main.srp", b"../outside.srp"))
        expected = (b'project "first-project" {\n'
                    b'    version: "0.1.0"\n'
                    b'    entry: "src/main.srp"\n'
                    b'    type: "application"\n'
                    b'    dependencies {}\n}\n')
        for version in ("0.0.6-alpha.20", "0.0.8-alpha.1"):
            with self.subTest(version=version):
                name, valid, invalid = scaffold_contract(version)
                self.assertEqual(name, "scarp.project")
                self.assertEqual(valid, expected)
                self.assertEqual(invalid, expected.replace(b"src/main.srp", b"../outside.srp"))

    def test_unknown_scaffold_version_fails_closed(self):
        for version in ("0.0.7-alpha.1", "0.0.8-alpha.2", "0.0.8", "main"):
            with self.subTest(version=version):
                with self.assertRaisesRegex(CliSmokeError, "unreviewed scaffold contract"):
                    scaffold_contract(version)

    def test_require_checks_exact_output_and_status(self):
        require(self.output(stdout=b"hello\n"), "exec", stdout=b"hello\n", stderr=b"")
        with self.assertRaisesRegex(CliSmokeError, "stdout mismatch"):
            require(self.output(stdout=b"wrong"), "exec", stdout=b"expected")
        with self.assertRaisesRegex(CliSmokeError, "exit"):
            require(self.output(code=1), "verify", stdout=b"")
        with self.assertRaisesRegex(CliSmokeError, "unexpected stderr"):
            require(self.output(stderr=b"warning"), "verify", stderr=b"")

    def test_require_can_check_inspection_and_error_streams(self):
        require(self.output(stdout=b"tokens"), "inspect", nonempty_stdout=True)
        require(self.output(code=1, stderr=b"error"), "invalid", code=1,
                stdout=b"", nonempty_stderr=True)
        with self.assertRaisesRegex(CliSmokeError, "expected nonempty stdout"):
            require(self.output(), "inspect", nonempty_stdout=True)
        with self.assertRaisesRegex(CliSmokeError, "expected a diagnostic"):
            require(self.output(code=1), "invalid", code=1, nonempty_stderr=True)

    @patch("verify_cli.subprocess.run")
    def test_invoke_passes_arguments_without_shell(self, runner):
        runner.return_value = self.output(stdout=b"ok")
        compiler = Path("scarp")
        result = invoke(compiler, "verify", "example.srp", timeout=7)
        self.assertEqual(result.stdout, b"ok")
        runner.assert_called_once_with(
            ["scarp", "verify", "example.srp"],
            cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            timeout=7, check=False,
        )

    @patch("verify_cli.subprocess.run")
    def test_invoke_reports_timeout(self, runner):
        runner.side_effect = subprocess.TimeoutExpired(["scarp"], 2)
        with self.assertRaisesRegex(CliSmokeError, "exceeded 2s"):
            invoke(Path("scarp"), "verify", "example.srp", timeout=2)


    @patch("verify_cli.smoke_test")
    def test_explicit_candidate_version_forwarded_without_changing_default(self, smoke):
        self.assertEqual(main(["--compiler", str(Path(__file__).resolve()),
                               "--expected-version", "0.0.6-alpha.14"]), 0)
        smoke.assert_called_once_with(Path(__file__).resolve(), 15,
                                      expected_version="0.0.6-alpha.14")
        smoke.reset_mock()
        self.assertEqual(main(["--compiler", str(Path(__file__).resolve())]), 0)
        smoke.assert_called_once_with(Path(__file__).resolve(), 15,
                                      expected_version=None)

if __name__ == "__main__":
    unittest.main()
