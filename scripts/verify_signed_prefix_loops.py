#!/usr/bin/env python3
"""Verify the signed-prefix loop lab against Scarp v0.0.8-alpha.1."""

from __future__ import annotations

import argparse
import hashlib
from itertools import accumulate, product
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / "tutorials" / "signed-prefix-loops"
VERSION = "0.0.8-alpha.1"
PIN = "1fb543716cdac3ecf99d271a071c3129cfc6ab86"
LINUX_SHA256 = "eba9810c7a54d2f9517f8eb1c24e3b11021ae9883b9b00a02c7c70990a1debb6"
ERRORS = (
    ("immutable-index", "verify", "repeat 1 as i { i = 2; }", "E0013"),
    ("check-zero-body", "verify", "repeat 0 as i { var flag = false; flag = 1; }", "E0015"),
    ("negative-count", "exec", "print(7); repeat -1 as i { print(i); }", "E0019"),
)


def oracle(values: tuple[int, ...], target: int) -> tuple[int, int, bool]:
    """Find the first qualifying prefix, including the empty prefix."""
    sums = tuple(accumulate(values, initial=0))
    first = next((index for index, total in enumerate(sums) if total >= target), None)
    return (len(values), sums[-1], False) if first is None else (first, sums[first], True)


def cases():
    # Exhaust empty to small signed sequences plus exact-boundary and no-hit targets.
    for size in range(5):
        for values in product((-3, 0, 2), repeat=size):
            for target in range(-1, 6):
                yield values, target


def scarp_probe(case_slice) -> str:
    lines = ['import "prefix.srp" as prefix;']
    for values, target in case_slice:
        sequence = f"[integer: {', '.join(map(str, values))}]" if values else "[integer:]"
        count, total, hit = oracle(values, target)
        expected = f"({count}, {total}, {str(hit).lower()})"
        for entry in ("by_repeat", "by_while"):
            lines.append(f"assert(prefix.{entry}({sequence}, {target}) == {expected});")
    return "\n".join(lines) + "\n"


def command(compiler: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [str(compiler), *args], cwd=ROOT, input=b"", capture_output=True,
        check=False, timeout=30,
    )


def checked_output(result: subprocess.CompletedProcess, stdout: bytes, label: str) -> None:
    if result.returncode or result.stderr or result.stdout != stdout:
        raise ValueError(
            f"{label}: exit={result.returncode}, expected stdout={stdout!r}, "
            f"actual stdout={result.stdout!r}, stderr={result.stderr!r}"
        )


def check_compiler(compiler: Path, compiler_source: Path | None) -> None:
    if compiler_source is None:
        if hashlib.sha256(compiler.read_bytes()).hexdigest() != LINUX_SHA256:
            raise ValueError("provide the official Linux x86-64 binary or --compiler-source")
    else:
        head = subprocess.check_output(
            ["git", "-C", str(compiler_source), "rev-parse", "HEAD"], timeout=15
        ).decode("ascii").strip()
        if head != PIN:
            raise ValueError(f"compiler source HEAD {head} does not match {PIN}")
    checked_output(command(compiler, "version"), f"scarp {VERSION}\n".encode("ascii"), "version")


def check_diagnostic(result: subprocess.CompletedProcess, code: str, label: str) -> None:
    if result.returncode != 1 or result.stdout:
        raise ValueError(f"{label}: expected exit 1 and atomic (empty) stdout; got {result!r}")
    diagnostic = json.loads(result.stderr)
    if (not isinstance(diagnostic, dict)
            or diagnostic.get("schema_version") != 1
            or diagnostic.get("code") != code):
        raise ValueError(f"{label}: expected schema 1 and {code}; got {diagnostic!r}")


def verify(compiler: Path, compiler_source: Path | None) -> None:
    check_compiler(compiler, compiler_source)
    lesson, expected = LAB / "lesson.srp", (LAB / "lesson.stdout").read_bytes()
    expected.decode("utf-8")
    if b"\r" in expected or not expected.endswith(b"\n"):
        raise ValueError("expected a UTF-8 LF fixture")
    checked_output(command(compiler, "verify", str(lesson)), b"", "lesson verify")
    checked_output(command(compiler, "exec", str(lesson)), expected, "lesson exec")
    all_cases = tuple(cases())
    with tempfile.TemporaryDirectory(prefix="scarp-signed-prefix-") as directory:
        folder = Path(directory)
        shutil.copyfile(LAB / "prefix.srp", folder / "prefix.srp")
        probe = folder / "probe.srp"
        batch_size = 48
        for start in range(0, len(all_cases), batch_size):
            probe.write_bytes(scarp_probe(all_cases[start:start + batch_size]).encode("utf-8"))
            label = f"oracle cases {start + 1}..{min(start + batch_size, len(all_cases))}"
            checked_output(command(compiler, "verify", str(probe)), b"", f"{label} verify")
            checked_output(command(compiler, "exec", str(probe)), b"", f"{label} exec")
        for label, mode, source, code in ERRORS:
            probe.write_bytes((source + "\n").encode("utf-8"))
            check_diagnostic(
                command(compiler, mode, "--diagnostic-format=json", str(probe)), code, label
            )
    print(f"PASS: byte-exact lesson, {len(all_cases)} input cases × 2 implementations, "
          f"{len(ERRORS)} diagnostics (including atomic runtime output).")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--compiler", type=Path, required=True)
    parser.add_argument("--compiler-source", type=Path)
    args = parser.parse_args()
    try:
        verify(args.compiler.resolve(), args.compiler_source)
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        parser.exit(1, f"FAIL: {error}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
