"""Offline tests for candidate identity, publication, and failure aggregation."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import qualify_compiler_candidate as candidate

V = "0.0.8-alpha.1"
SHA = "a" * 40
OTHER = "b" * 40
REF = "refs/tags/v" + V


def result(code=0, stdout=b"", stderr=b""):
    return subprocess.CompletedProcess([], code, stdout, stderr)


class CandidateTests(unittest.TestCase):
    def test_identity_strictly_validates_inputs(self):
        candidate.validate_identity(V, SHA)
        candidate.validate_identity("1.0.0", SHA)
        for version, commit in (("v" + V, SHA), (V + "\n", SHA), (V, "main"),
                                (V, SHA.upper()), ("$(echo x)", SHA)):
            with self.subTest(version=version, commit=commit):
                with self.assertRaises(candidate.QualificationError):
                    candidate.validate_identity(version, commit)

    def test_publication_rejects_draft_missing_and_wrong_kind(self):
        good = {"tagName": "v" + V, "isDraft": False, "isPrerelease": True,
                "publishedAt": "2026-12-02T12:00:00Z"}
        candidate.validate_release_metadata(good, V)
        for override in ({"isDraft": True}, {"publishedAt": None},
                         {"publishedAt": ""}, {"isPrerelease": False},
                         {"isPrerelease": 1}, {"tagName": "other"}):
            with self.subTest(override=override), self.assertRaises(candidate.QualificationError):
                candidate.validate_release_metadata(dict(good, **override), V)

    def test_tag_resolution_lightweight_and_annotated(self):
        self.assertEqual(candidate.tag_target(f"{SHA}\t{REF}\n".encode(), V), SHA)
        self.assertEqual(candidate.tag_target(
            f"{OTHER}\t{REF}\n{SHA}\t{REF}^{{}}\n".encode(), V), SHA)

    def test_tag_resolution_fails_closed(self):
        for raw in (b"", f"{SHA}\t{REF}^{{}}\n".encode(),
                    f"{SHA}\t{REF}\n{OTHER}\t{REF}\n".encode(),
                    f"{SHA}\trefs/heads/main\n".encode(), b"bad\tref\n"):
            with self.subTest(raw=raw), self.assertRaises(candidate.QualificationError):
                candidate.tag_target(raw, V)

    def test_live_identity_requires_matching_peeled_sha(self):
        raw = json.dumps({"tagName": "v" + V, "isDraft": False,
                          "isPrerelease": True, "publishedAt": "now"}).encode()
        with patch.object(candidate, "checked", side_effect=[raw, f"{SHA}\t{REF}\n".encode()]):
            candidate.verify_publication(V, SHA)
        with patch.object(candidate, "checked", side_effect=[raw, f"{OTHER}\t{REF}\n".encode()]):
            with self.assertRaisesRegex(candidate.QualificationError, "release tag resolves"):
                candidate.verify_publication(V, SHA)

    def test_checkout_rejects_wrong_sha_dirty_tree_or_wrong_binary_version(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory).resolve()
            binary = source / "target/debug" / ("scarp.exe" if sys.platform == "win32" else "scarp")
            binary.parent.mkdir(parents=True)
            binary.touch()
            prefix = [str(source).encode() + b"\n", SHA.encode() + b"\n", b""]
            with patch.object(candidate, "checked", side_effect=prefix + [f"scarp {V}\n".encode()]):
                candidate.verify_checkout(source, binary, V, SHA)
            for responses, message in (
                ([prefix[0], OTHER.encode() + b"\n"], "checkout is"),
                ([*prefix[:2], b" M Cargo.toml\n"], "dirty"),
                (prefix + [b"scarp wrong\n"], "version mismatch"),
            ):
                with self.subTest(message=message), patch.object(candidate, "checked", side_effect=responses):
                    with self.assertRaisesRegex(candidate.QualificationError, message):
                        candidate.verify_checkout(source, binary, V, SHA)

    def test_suite_collection_continues_after_failures(self):
        with patch.object(candidate, "capture", side_effect=[
            result(stdout=b"ok"), result(1, stderr=b"bad"),
            subprocess.TimeoutExpired("x", 1), OSError("missing"), result(),
        ]) as run:
            rows = candidate.run_suites(Path("scarp"), V, 1)
        self.assertEqual([r["status"] for r in rows], ["pass", "fail", "timeout", "error", "pass"])
        self.assertEqual(len(run.call_args_list), len(candidate.SUITES))
        self.assertIn("--expected-version", run.call_args_list[2].args[0])
        self.assertNotIn("--expected-version", run.call_args_list[0].args[0])

    def test_output_excerpts_are_bounded_and_unicode_safe(self):
        with patch.object(candidate, "capture", return_value=result(stdout=b"a" * 9000 + b"\xff")):
            rows = candidate.run_suites(Path("scarp"), V, 1)
        self.assertEqual(len(rows[0]["stdout_tail"]), 8192)
        self.assertTrue(rows[0]["stdout_tail"].endswith("\ufffd"))

    def test_report_never_treats_partial_results_as_success(self):
        rows = [{"suite": "cli-contract", "status": "fail"}]
        with patch.object(candidate, "verify_checkout"), patch.object(candidate, "run_suites", return_value=rows), \
                patch.object(candidate, "checked", side_effect=[SHA.encode(), b"", SHA.encode(), b""]):
            report = candidate.qualify(Path("src"), Path("scarp"), V, SHA, 1)
        self.assertFalse(report["passed"])
        self.assertFalse(report["publication_verified"])
        self.assertEqual(report["course_commit"], SHA)

    def test_empty_or_incomplete_success_list_cannot_pass(self):
        for rows in ([], [{"suite": "numbered-lessons", "status": "pass"}]):
            with self.subTest(rows=rows), patch.object(candidate, "verify_checkout"), \
                    patch.object(candidate, "run_suites", return_value=rows), \
                    patch.object(candidate, "checked", side_effect=[SHA.encode(), b"", SHA.encode(), b""]):
                report = candidate.qualify(Path("src"), Path("scarp"), V, SHA, 1)
            self.assertFalse(report["passed"])

    def test_course_mutation_blocks_report(self):
        with patch.object(candidate, "verify_checkout"), patch.object(candidate, "run_suites", return_value=[]), \
                patch.object(candidate, "checked", side_effect=[SHA.encode(), b"", OTHER.encode()]):
            with self.assertRaisesRegex(candidate.QualificationError, "course changed"):
                candidate.qualify(Path("src"), Path("scarp"), V, SHA, 1)

    def test_main_writes_report_and_preserves_existing_file(self):
        with tempfile.TemporaryDirectory() as directory:
            report = Path(directory) / "report.json"
            args = ["--version", V, "--commit", SHA, "--compiler-source", directory,
                    "--compiler", "scarp", "--report", str(report)]
            with patch.object(candidate, "qualify", return_value={"passed": False}):
                self.assertEqual(candidate.main(args), 1)
                self.assertEqual(json.loads(report.read_text()), {"passed": False})
                self.assertEqual(candidate.main(args), 2)
            self.assertEqual(json.loads(report.read_text()), {"passed": False})

    def test_workflow_has_no_deployment_and_tests_exact_source(self):
        path = candidate.ROOT / ".github/workflows/compiler-candidate.yml"
        text = path.read_text(encoding="utf-8")
        self.assertIn("os: [ubuntu-latest, windows-latest, macos-15]", text)
        self.assertIn(
            "  CANDIDATE_COMMIT: ${{ github.event_name == 'pull_request' && "
            "'1fb543716cdac3ecf99d271a071c3129cfc6ab86' || inputs.commit }}",
            text,
        )
        checkout = text.split("- name: Check out exact compiler source", 1)[1].split("- name:", 1)[0]
        self.assertIn("repository: scarp-lang/scarp", checkout)
        self.assertIn("ref: ${{ env.CANDIDATE_COMMIT }}", checkout)
        self.assertIn("cargo build --locked --offline", text)
        self.assertLess(text.index("--publication-only"), text.index("Check out exact compiler source"))
        self.assertIn("if: always()", text)
        self.assertNotIn("deploy-pages", text)
        self.assertNotIn("contents: write", text)


if __name__ == "__main__":
    unittest.main()
