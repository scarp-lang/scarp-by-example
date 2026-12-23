"""Regression tests for the independently pinned learning-project verifier."""

from __future__ import annotations

import json
import unittest
from pathlib import Path
from unittest.mock import patch

import verify_applied_labs as labs


CASE = labs.Example(
    "demo", Path("demo"), "café 5\n".encode(), ("tests/boundary.srp", "tests/basic.srp")
)
# Real discovery order is independent of the course's sorted inventory.
CASE = labs.Example(CASE.key, CASE.path, CASE.expected, tuple(sorted(CASE.tests)))


def encoded(value: object) -> bytes:
    return json.dumps(value).encode()


def report(mode: str = "run") -> dict:
    return {
        "schema_version": 1,
        "mode": mode,
        "discovered": 2,
        "passed": 2 if mode == "run" else 0,
        "failed": 0,
        "tests": [
            {"path": name, "status": "passed" if mode == "run" else "discovered"}
            for name in reversed(CASE.tests)
        ],
    }


class CompilerReportTests(unittest.TestCase):
    def test_both_modes_and_platform_separators(self) -> None:
        for mode in ("list", "run"):
            with self.subTest(mode=mode):
                data = report(mode)
                data["tests"][0]["path"] = data["tests"][0]["path"].replace("/", chr(92))
                labs.verify_test_report(encoded(data), CASE, mode)

    def test_mismatched_rules_are_not_inferred_from_exit_status(self) -> None:
        changes = (
            ("discovered", 0),
            ("passed", True),
            ("failed", 1),
            ("schema_version", True),
            ("mode", "list"),
        )
        for field, bad_value in changes:
            with self.subTest(field=field):
                data = report()
                data[field] = bad_value
                with self.assertRaises(labs.LabFailure):
                    labs.verify_test_report(encoded(data), CASE, "run")

    def test_duplicate_path_does_not_replace_another_expected_test(self) -> None:
        data = report()
        data["tests"][0] = data["tests"][1]
        with self.assertRaisesRegex(labs.LabFailure, "duplicated test inventory"):
            labs.verify_test_report(encoded(data), CASE, "run")

    def test_inventory_rejects_absolutes_traversal_or_wrong_status(self) -> None:
        for name in ("C:/test/basic.srp", "tests/../tests/basic.srp", "tests/./basic.srp"):
            with self.subTest(name=name):
                data = report()
                data["tests"][0]["path"] = name
                with self.assertRaisesRegex(labs.LabFailure, "unknown test path"):
                    labs.verify_test_report(encoded(data), CASE, "run")
        data = report()
        data["tests"][0]["status"] = "discovered"
        with self.assertRaisesRegex(labs.LabFailure, "unexpected status"):
            labs.verify_test_report(encoded(data), CASE, "run")

    def test_json_rejects_malformed_duplicates_and_wrong_shape(self) -> None:
        for data in (
            b'{"schema_version": 1, "schema_version": 1}',
            b'{"schema_version": 1, "name": "\xff"}',
            b'[{"schema_version": 1}]',
            b'{"schema_version": 1} trailing text',
        ):
            with self.subTest(data=data):
                with self.assertRaises(labs.LabFailure):
                    labs.require_json(data, "test")

    def test_metadata_must_identify_lowercase_manifest_and_entry(self) -> None:
        data = {
            "schema_version": 1,
            "name": CASE.key,
            "version": "0.1.0",
            "type": "application",
            "entry": "src/main.srp",
            "manifest": "scarp.project",
            "format": "v2",
        }
        labs.verify_metadata(encoded(data), CASE.key)
        for field, invalid in (("manifest", "Scarp.project"), ("entry", "src/other.srp"), ("name", "other")):
            with self.subTest(field=field):
                with self.assertRaisesRegex(labs.LabFailure, f"unexpected {field}"):
                    labs.verify_metadata(encoded(data | {field: invalid}), CASE.key)


class LabLaunchTests(unittest.TestCase):
    def test_success_uses_both_launches_and_machine_readable_results(self) -> None:
        key = CASE.key
        metadata = encoded(
            {
                "schema_version": 1,
                "name": key,
                "version": "0.1.0",
                "type": "application",
                "entry": "src/main.srp",
                "manifest": "scarp.project",
                "format": "v2",
            }
        )
        binary = Path("scarp")
        outputs = (b"", CASE.expected, CASE.expected, metadata, encoded(report("list")), encoded(report()))
        with patch.object(labs, "run", side_effect=outputs) as run:
            self.assertEqual(labs.verify_project(binary, CASE), 2)
        self.assertEqual(
            [entry.args[2:] for entry in run.call_args_list],
            [
                ("verify", "."),
                ("run", "."),
                ("exec",),
                ("project", "info", "--json", "."),
                ("test", "--list", "--json", "."),
                ("test", "--require-tests", "--json", "."),
            ],
        )

    def test_explicit_and_implicit_outputs_must_both_be_exact(self) -> None:
        for explicit, implicit, marker in (
            (b"cafe 5\n", CASE.expected, "launched output differs"),
            (CASE.expected, CASE.expected.replace(b"\n", b"\r\n"), "implicit exec output differs"),
        ):
            with self.subTest(explicit=explicit, implicit=implicit):
                with patch.object(labs, "run", side_effect=(b"", explicit, implicit)) as run:
                    with self.assertRaisesRegex(labs.LabFailure, marker):
                        labs.verify_project(Path("scarp"), CASE)
                self.assertEqual(run.call_count, 3)

    def test_catalog_reports_missing_and_nonexistent_guides(self) -> None:
        good = b"[EN](demo/README.md) [HI](demo/README.hi.md)\n"
        with patch.object(labs, "read_utf8", return_value=good):
            labs.verify_catalog(Path("lessons"), [CASE.path])
        for version, message in (
            (good.replace(b"demo/README.hi.md", b"phantom/README.hi.md"), "missing: demo/README.hi.md"),
            (good + good, "repeats a guide"),
        ):
            with self.subTest(version=version):
                with patch.object(labs, "read_utf8", return_value=version):
                    with self.assertRaisesRegex(labs.LabFailure, message):
                        labs.verify_catalog(Path("lessons"), [CASE.path])


if __name__ == "__main__":
    unittest.main()
