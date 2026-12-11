"""The two reviewed current compiler releases have a different native flag."""

import unittest

from verify_cli import CliSmokeError, scaffold_contract, scaffold_profile, validate_capabilities


def capabilities(version, native):
    return {"schema_version": 1, "version": version, "static_verify": True,
            "project_workflow": True, "native_executable": native}


class CurrentPrereleaseSmokeContract(unittest.TestCase):
    def test_reviewed_current_releases_require_true(self):
        for version in ("0.0.8-alpha.1", "0.0.8-alpha.2"):
            with self.subTest(version=version):
                validate_capabilities(capabilities(version, True), version)
                for false_value in (False, 1, "true", None):
                    with self.assertRaisesRegex(CliSmokeError, "unsupported capabilities"):
                        validate_capabilities(capabilities(version, false_value), version)

    def test_historical_release_requires_false(self):
        version = "0.0.6-alpha.20"
        validate_capabilities(capabilities(version, False), version)
        with self.assertRaisesRegex(CliSmokeError, "unsupported capabilities"):
            validate_capabilities(capabilities(version, True), version)

    def test_binary_cannot_select_its_own_expected_version(self):
        for expected, reported in (("0.0.8-alpha.2", "0.0.8-alpha.1"),
                                   ("0.0.6-alpha.20", "0.0.8-alpha.2")):
            with self.assertRaises(CliSmokeError):
                validate_capabilities(capabilities(reported, True), expected)
        with self.assertRaises(CliSmokeError):
            validate_capabilities([], "0.0.8-alpha.2")

    def test_current_scaffold_matches_reviewed_v2_bytes_not_future_versions(self):
        legacy_v2 = scaffold_contract("0.0.6-alpha.20")
        for version in ("0.0.8-alpha.1", "0.0.8-alpha.2"):
            self.assertEqual(scaffold_contract(scaffold_profile(version)), legacy_v2)
        with self.assertRaisesRegex(CliSmokeError, "unreviewed scaffold contract"):
            scaffold_contract(scaffold_profile("0.0.8-alpha.3"))


if __name__ == "__main__":
    unittest.main()
