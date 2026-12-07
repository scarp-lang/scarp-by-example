from pathlib import Path
import subprocess
import unittest
from unittest.mock import patch

from verify_signed_prefix_loops import (
    PIN, VERSION, cases, check_compiler, check_diagnostic, oracle, scarp_probe,
)


class SignedPrefixTests(unittest.TestCase):
    def test_empty_prefix_is_a_real_hit(self):
        self.assertEqual(oracle((), 1), (0, 0, False))
        self.assertEqual(oracle((), 0), (0, 0, True))
        self.assertEqual(oracle((9, -3), -1), (0, 0, True))

    def test_signed_prefix_is_not_monotonic(self):
        self.assertEqual(oracle((4, -6, 9, 99), 7), (3, 7, True))
        self.assertEqual(oracle((8, -30, 22), 7), (1, 8, True))
        self.assertEqual(oracle((4, -6, 1), 7), (3, -1, False))

    def test_exhaustive_inventory(self):
        corpus = list(cases())
        self.assertEqual(len(corpus), 847)
        self.assertEqual(len(set(corpus)), len(corpus))
        self.assertEqual({values for values, target in corpus if target == 5 and len(values) == 1},
                         {(-3,), (0,), (2,)})

    def test_probe_checks_both_implementations_separately(self):
        self.assertEqual(scarp_probe([((), 1), ((2, -3), 2)]).splitlines(), [
            'import "prefix.srp" as prefix;',
            'assert(prefix.by_repeat([integer:], 1) == (0, 0, false));',
            'assert(prefix.by_while([integer:], 1) == (0, 0, false));',
            'assert(prefix.by_repeat([integer: 2, -3], 2) == (1, 2, true));',
            'assert(prefix.by_while([integer: 2, -3], 2) == (1, 2, true));',
        ])

    def test_requires_atomic_output_and_exact_diagnostic(self):
        report = b'{"schema_version":1,"code":"E0019"}'
        check_diagnostic(subprocess.CompletedProcess([], 1, b'', report), "E0019", "negative")
        for code, stdout, stderr in [
            (0, b'', report), (1, b'7\n', report), (1, b'', report.replace(b'19', b'15')),
        ]:
            with self.subTest(code=code, stdout=stdout, stderr=stderr), self.assertRaises(ValueError):
                check_diagnostic(
                    subprocess.CompletedProcess([], code, stdout, stderr), "E0019", "negative"
                )

    def test_version_alone_is_not_release_identity(self):
        ok = subprocess.CompletedProcess([], 0, f"scarp {VERSION}\n".encode("ascii"), b"")
        with patch("verify_signed_prefix_loops.subprocess.check_output", return_value=b"wrong\n"):
            with self.assertRaisesRegex(ValueError, "does not match"):
                check_compiler(Path("scarp"), Path("source"))
        with (
            patch("verify_signed_prefix_loops.subprocess.check_output", return_value=PIN.encode()),
            patch("verify_signed_prefix_loops.command", return_value=ok),
        ):
            check_compiler(Path("scarp"), Path("source"))


if __name__ == "__main__":
    unittest.main()
