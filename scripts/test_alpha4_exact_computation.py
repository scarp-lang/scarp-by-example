import math
from pathlib import Path
import subprocess
import tempfile
import unittest
from verify_alpha4_exact_computation import (
    WORKSHOP, WorkshopError, inventory, read_fixture, success, failure,
    trunc_divmod, fib, root, prime, next_prime, vectors, render,
)


class VerifierTests(unittest.TestCase):
    def test_inventory(self):
        inventory(WORKSHOP)

    def test_bad_fixture(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/"test.stdout"
            for content in (b"", b"a", b"a\r\n", b"\xef\xbb\xbfabc\n", b"\0\n", b"a"*65537+b"\n"):
                with self.subTest(content=content[:12]):
                    path.write_bytes(content)
                    with self.assertRaises(WorkshopError):
                        read_fixture(path)

    def test_utf8_fixture(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/"test.stdout"
            content = "नमस्ते\n".encode("utf-8")
            path.write_bytes(content)
            self.assertEqual(read_fixture(path),content)

    def test_success(self):
        success(subprocess.CompletedProcess([],0,b"1\n",b""),b"1\n","test")

    def test_reject_extra_output(self):
        with self.assertRaises(WorkshopError):
            success(subprocess.CompletedProcess([],0,b"1\n2\n",b""),b"1\n","test")

    def test_reject_stderr(self):
        with self.assertRaises(WorkshopError):
            success(subprocess.CompletedProcess([],0,b"1\n",b"error"),b"1\n","test")

    def test_failure_atomicity(self):
        failure(subprocess.CompletedProcess([],1,b"",b"error E0034"),"E0034","test")
        for result in (
            subprocess.CompletedProcess([],0,b"",b"E0034"),
            subprocess.CompletedProcess([],1,b"pending\n",b"E0034"),
            subprocess.CompletedProcess([],1,b"",b"E00340"),
        ):
            with self.assertRaises(WorkshopError):
                failure(result,"E0034","test")

    def test_truncation(self):
        for a in range(-20,21):
            for b in (-7,-3,1,3,7):
                q,r = trunc_divmod(a,b)
                self.assertEqual(a,q*b+r)
                self.assertLess(abs(r),abs(b))
                self.assertTrue(r==0 or (r<0)==(a<0))
        self.assertEqual(trunc_divmod(-17,5),(-3,-2))

    def test_fibonacci(self):
        self.assertEqual(fib(100),354224848179261915075)
        self.assertEqual(fib(0),0)

    def test_roots(self):
        for k in (2,3,5,7):
            for n in (0,1,2,13**k-1,13**k,13**k+1):
                r = root(n,k)
                self.assertLessEqual(r**k,n)
                self.assertGreater((r+1)**k,n)

    def test_primes(self):
        self.assertFalse(prime(-7))
        self.assertTrue(prime(97))
        self.assertEqual(next_prime(97),101)
        self.assertEqual(next_prime(-7),2)

    def test_oracle_determinism(self):
        cases = list(vectors())
        self.assertEqual(cases,list(vectors()))
        self.assertEqual(len(cases),332)
        for start in range(0,len(cases),16):
            source, expected = render(cases[start:start+16])
            self.assertEqual(source.count(b"print("),len(expected.splitlines()))

    def test_empty_batch(self):
        with self.assertRaises(WorkshopError):
            render([])


if __name__ == "__main__":
    unittest.main()
