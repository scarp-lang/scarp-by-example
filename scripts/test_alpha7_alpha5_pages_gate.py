"""Protect compiler verification and main-only publication for the tensor workshop."""

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / ".github/workflows/pages.yml"
TARGET = ROOT / "tutorials/alpha7-alpha5-tensors/compiler-target.json"
CHECKOUT = "Check out independently pinned v0.0.7-alpha.5 workshop compiler"
BUILD = "Build independently pinned v0.0.7-alpha.5 compiler"
VERIFY = "Verify tensor and native workshop before publication"
GATE = (
    "if: github.ref == 'refs/heads/main' && "
    "(github.event_name == 'push' || github.event_name == 'workflow_dispatch')"
)


class Alpha5PublicationTests(unittest.TestCase):
    def setUp(self):
        self.workflow = WORKFLOW.read_text(encoding="utf-8")
        self.manifest = json.loads(TARGET.read_text(encoding="utf-8"))
        self.build, self.deploy = self.workflow.split("\n  deploy:\n", 1)
        self.steps = dict(re.findall(
            r"^      - name: ([^\n]+)\n(.*?)(?=^      - name: |\Z)",
            self.build, re.MULTILINE | re.DOTALL,
        ))

    def test_checkout_matches_independent_release_manifest(self):
        checkout = self.steps[CHECKOUT]
        self.assertIn("repository: scarp-lang/scarp", checkout)
        self.assertRegex(self.manifest["source_commit"], r"^[a-f0-9]{40}$")
        self.assertIn("ref: " + self.manifest["source_commit"], checkout)
        self.assertIn("path: .compiler-alpha7-alpha5", checkout)
        self.assertIn("persist-credentials: false", checkout)

    def test_locked_compiler_and_exact_verifier_are_required(self):
        self.assertIn(
            "cargo build --locked --offline --manifest-path "
            ".compiler-alpha7-alpha5/Cargo.toml", self.steps[BUILD],
        )
        self.assertIn(
            "python scripts/verify_alpha7_alpha5_tensors.py "
            "--compiler .compiler-alpha7-alpha5/target/debug/scarp "
            "--compiler-source .compiler-alpha7-alpha5", self.steps[VERIFY],
        )
        for name in (CHECKOUT, BUILD, VERIFY):
            self.assertNotRegex(self.steps[name], r"(?m)^\s*(if|continue-on-error):")

    def test_verifier_precedes_site_generation_and_upload(self):
        ordered = [CHECKOUT, BUILD, VERIFY, "Generate static course catalog",
                   "Audit local links, fragment IDs, canonical URLs and sitemap",
                   "Configure Pages", "Upload verified site"]
        positions = [self.build.index("- name: " + name) for name in ordered]
        self.assertEqual(positions, sorted(positions))

    def test_all_publication_steps_are_main_only(self):
        for name in ("Configure Pages", "Upload verified site"):
            self.assertIn(GATE, self.steps[name])
        self.assertIn("\n    " + GATE + "\n", "\n" + self.deploy)
        self.assertIn("\n    needs: build\n", "\n" + self.deploy)


if __name__ == "__main__":
    unittest.main()
