#!/usr/bin/env python3
"""Run the release-pinned contract lesson and verify exact failure sites."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

WORKSHOP = Path(__file__).resolve().parents[1] / "tutorials" / "alpha1-contracts"
VERSION = b"scarp 0.0.8-alpha.1"
PIN = "1fb543716cdac3ecf99d271a071c3129cfc6ab86"
MODULE = "lib/reservation.srp"
# Expected semantic landmarks, independent of machine-specific file names.
FAILURES = {
    "needs-first.srp": ("E0026", "needs contract failed", MODULE, 3, "needs count >= 0;"),
    "needs-second.srp": ("E0026", "needs contract failed", MODULE, 4, "needs end >= start;"),
    "ensures.srp": ("E0026", "ensures contract failed", MODULE, 5, "ensures result <= end;"),
    "default-overflow.srp": ("E0007", "integer arithmetic overflow", MODULE, 2, "+"),
}


def run(compiler: Path, *args: str, workshop: Path = WORKSHOP) -> subprocess.CompletedProcess[bytes]:
    return subprocess.run([str(compiler), *args], cwd=workshop, input=b"",
                          capture_output=True, timeout=30, check=False)


def success(result: subprocess.CompletedProcess[bytes], label: str,
            expected: bytes = b"") -> None:
    if (result.returncode, result.stdout, result.stderr) != (0, expected, b""):
        raise ValueError(f"{label}: exit={result.returncode}, "
                         f"stdout={result.stdout!r}, stderr={result.stderr!r}")


def expected_location(workshop: Path, file: str, line: int, fragment: str) -> dict:
    lines = (workshop / file).read_bytes().splitlines(keepends=True)
    decoded = lines[line - 1].decode("utf-8")
    if decoded.count(fragment) != 1:
        raise ValueError(f"{file}:{line}: expected exactly one {fragment!r}")
    column = decoded.index(fragment)
    start = sum(map(len, lines[:line - 1])) + len(decoded[:column].encode("utf-8"))
    return {
        "span": [start, start + len(fragment.encode("utf-8"))],
        "start": {"line": line, "column": column + 1},
        "end": {"line": line, "column": column + len(fragment) + 1},
    }


def check_location(workshop: Path, location: dict, file: str,
                   line: int, fragment: str) -> None:
    path = workshop / location["path"]
    if path.resolve() != (workshop / file).resolve():
        raise ValueError(f"wrong source file: {path.name}; expected {file}")
    expected = expected_location(workshop, file, line, fragment)
    if any(location.get(field) != data for field, data in expected.items()):
        raise ValueError(f"{file}:{line}: expected location {expected}, got {location}")


def check_failure(result: subprocess.CompletedProcess[bytes], file: str,
                  workshop: Path = WORKSHOP) -> None:
    code, message, module, line, fragment = FAILURES[file]
    if result.returncode != 1 or result.stdout:
        raise ValueError(f"{file}: expected exit 1 and empty stdout; got exit "
                         f"{result.returncode}, stdout={result.stdout!r}")
    report = json.loads(result.stderr.decode("utf-8"))
    if (report.get("schema_version"), report.get("severity"), report.get("code"),
        report.get("span_encoding"), report.get("column_encoding"),
        report.get("position_base")) != (1, "error", code, "utf-8-bytes", "unicode-scalar", 1):
        raise ValueError(f"{file}: unexpected diagnostic identity: {report}")
    if not report["message"].startswith(message):
        raise ValueError(f"{file}: wrong failure message: {report['message']}")
    check_location(workshop, report["primary"], module, line, fragment)
    # The human function-name text in this alpha can include an absolute path.
    # Validate the machine-readable related location, not that display spelling.
    (call,) = report["related"]
    if not call["message"].startswith("called funcra "):
        raise ValueError(f"{file}: missing function call note")
    call_line = (workshop / file).read_text(encoding="utf-8").splitlines()[3]
    expression = call_line.removeprefix("print(").removesuffix(");")
    check_location(workshop, call["location"], file, 4, expression)


def verify(compiler: Path, source: Path) -> None:
    commit = subprocess.check_output(
        ["git", "-C", str(source), "rev-parse", "HEAD"], timeout=15
    ).decode("ascii").strip()
    if commit != PIN:
        raise ValueError(f"expected pinned compiler source {PIN}; got {commit}")
    release = run(compiler, "version")
    if release.returncode != 0 or release.stdout.splitlines() != [VERSION] or release.stderr:
        raise ValueError(f"expected {VERSION!r}, got {release.stdout!r}")
    expected = (WORKSHOP / "success.stdout").read_bytes()
    for name in ("success.srp", *FAILURES):
        success(run(compiler, "verify", name), f"{name}: static verification")
        result = run(compiler, "exec", "--diagnostic-format=json", name)
        if name == "success.srp":
            success(result, name, expected)
        else:
            check_failure(result, name)
    print("alpha.1 contract workshop: 5 silent static checks, exact success stdout, "
          "4 atomic diagnostics with exact primary and related UTF-8 spans")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--compiler", type=Path, required=True)
    parser.add_argument("--compiler-source", type=Path, required=True)
    args = parser.parse_args()
    try:
        verify(args.compiler.resolve(), args.compiler_source.resolve())
    except (OSError, subprocess.SubprocessError, ValueError, KeyError, IndexError, TypeError) as error:
        print(f"contract workshop: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
