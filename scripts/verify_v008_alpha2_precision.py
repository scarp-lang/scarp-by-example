#!/usr/bin/env python3
"""Verify the separately pinned v0.0.8-alpha.2 numerical precision workshop."""

from __future__ import annotations

import argparse
import hashlib
import json
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

from verify_examples import ROOT, read_expected_stdout

WORKSHOP = ROOT / "tutorials" / "v008-alpha2-precision"
VERSION = "0.0.8-alpha.2"
PIN = "65dd873ef80347ca31b29b2e0e7b3d798337a568"
RELEASE = f"https://github.com/scarp-lang/scarp/releases/tag/v{VERSION}"
ARCHIVE_SHA = "0eb7f04b2589792e0cf10490b0d01f2286599f6e0099d647b5fc0b4943c23d71"
EXECUTABLE_SHA = "72dc607ea4ed6a56c13f12de8abc9cfbd6b902b0e9d7c53853e3553ccbbf3a3f"
PROGRAMS = ("tiny-midpoints", "large-midpoints")
INVALID = {"empty": ("[]", "E0034"), "rank": ("1.25", "E0034")}


def fixture_text(path: Path) -> str:
    data = path.read_bytes()
    if not data.endswith(b"\n") or b"\r" in data or data.startswith(b"\xef\xbb\xbf"):
        raise ValueError(f"noncanonical UTF-8/LF fixture: {path.name}")
    return data.decode("utf-8")


def check_inventory(folder: Path = WORKSHOP) -> None:
    if json.loads(fixture_text(folder / "compiler-target.json")) != {
        "version": VERSION,
        "release_tag": "v" + VERSION,
        "source_commit": PIN,
        "release_url": RELEASE,
        "status": "prerelease",
        "linux_x64_archive_sha256": ARCHIVE_SHA,
        "linux_x64_executable_sha256": EXECUTABLE_SHA,
    }:
        raise ValueError("precision workshop compiler pin drift")
    expected = {s + ext for s in PROGRAMS for ext in (".srp", ".stdout")}
    actual = {p.name for p in folder.iterdir() if p.suffix in (".srp", ".stdout")}
    if actual != expected:
        raise ValueError("precision workshop source/output inventory drift")
    diagnostics = folder / "diagnostics"
    if {p.name for p in diagnostics.iterdir()} != {name + ".srp" for name in INVALID}:
        raise ValueError("precision workshop diagnostic inventory drift")
    for name in sorted(expected):
        fixture_text(folder / name)
    for name in INVALID:
        fixture_text(diagnostics / (name + ".srp"))


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as reader:
        for block in iter(lambda: reader.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def verify_identity(compiler: Path, archive: Path | None, source: Path | None) -> None:
    if archive is not None:
        if sha256(archive) != ARCHIVE_SHA or sha256(compiler) != EXECUTABLE_SHA:
            raise ValueError("wrong Linux x64 release archive or executable SHA-256")
    elif source is not None:
        head = subprocess.check_output(["git", "-C", str(source), "rev-parse", "HEAD"],
                                       timeout=15).decode("ascii").strip()
        if head != PIN:
            raise ValueError(f"wrong compiler source HEAD: {head}")
        if subprocess.check_output(
            ["git", "-C", str(source), "status", "--porcelain", "--untracked-files=normal"],
            timeout=15,
        ):
            raise ValueError("compiler source checkout is not clean")
    else:
        raise ValueError("supply an official archive or exact clean compiler source")


def call(compiler: Path, *args: str) -> subprocess.CompletedProcess[bytes]:
    return subprocess.run([str(compiler), *args], cwd=ROOT, input=b"",
                          capture_output=True, timeout=30, check=False)


def require_success(result: subprocess.CompletedProcess[bytes], expected: bytes, label: str) -> None:
    if (result.returncode, result.stdout, result.stderr) != (0, expected, b""):
        raise ValueError(f"{label}: status={result.returncode}, "
                         f"stdout={result.stdout!r}, stderr={result.stderr!r}")


def require_runtime_error(result: subprocess.CompletedProcess[bytes], path: Path,
                          token: str, code: str) -> None:
    if result.returncode != 1 or result.stdout:
        raise ValueError(f"{path.name}: expected exit 1 and transactional empty stdout")
    report = json.loads(result.stderr.decode("utf-8"))
    primary = report.get("primary", {}) if isinstance(report, dict) else {}
    if not isinstance(report, dict) or report.get("schema_version") != 1 or report.get("code") != code:
        raise ValueError(f"{path.name}: expected schema 1 code {code}, got {report!r}")
    raw = path.read_bytes()
    start = raw.index(token.encode("ascii"))
    end = start + len(token)
    if report.get("span_encoding") != "utf-8-bytes" or primary.get("span") != [start, end]:
        raise ValueError(f"{path.name}: expected diagnostic span {[start, end]}, got {primary!r}")


def bits(x: float) -> int:
    return int.from_bytes(struct.pack(">d", x), "big")


def even_midpoint_bits(left: int, right: int) -> int:
    total = left + right
    index, remainder = divmod(abs(total), 2)
    return ((total < 0) << 63) | (index + (remainder and index % 2))


def verify_midpoint_grid(compiler: Path, target: Path) -> int:
    """Use exact signed integer counts of binary64 units, not float addition."""
    rows = []
    expected = []
    for left in range(-8, 9):
        for right in range(-8, 9):
            a, b = left * 5e-324, right * 5e-324
            if left == right == 0:
                a = b = 0.0
            vector = f"[{a!r}, {b!r}]"
            rows.extend((f"print(median({vector}));", f"print(quantile({vector}, 0.5));"))
            expected.extend([even_midpoint_bits(left, right)] * 2)
    target.write_bytes(("\n".join(rows) + "\n").encode("ascii"))
    require_success(call(compiler, "verify", str(target)), b"", "grid static verify")
    result = call(compiler, "exec", str(target))
    if result.returncode or result.stderr:
        raise ValueError(f"grid execution: {result.stderr!r}")
    observed = [bits(float(line)) for line in result.stdout.splitlines()]
    if observed != expected:
        mismatches = [i for i, (actual, want) in enumerate(zip(observed, expected)) if actual != want]
        raise ValueError(f"binary64 grid differs: {len(observed)} rows vs {len(expected)}, "
                         f"first unequal zero-based rows {mismatches[:6]}")
    return len(expected)


def verify(compiler: Path, archive: Path | None, source: Path | None) -> None:
    check_inventory()
    verify_identity(compiler, archive, source)
    version = f"scarp {VERSION}\n".encode()
    require_success(call(compiler, "--version"), version, "version")
    for stem in PROGRAMS:
        path = WORKSHOP / (stem + ".srp")
        require_success(call(compiler, "verify", str(path)), b"", stem + " verify")
        require_success(call(compiler, "exec", str(path)),
                        read_expected_stdout(path.with_suffix(".stdout")), stem + " stdout")
    for stem, (token, code) in INVALID.items():
        path = WORKSHOP / "diagnostics" / (stem + ".srp")
        require_success(call(compiler, "verify", str(path)), b"", stem + " static pass")
        require_runtime_error(call(compiler, "exec", "--diagnostic-format=json", str(path)),
                              path, token, code)
    with tempfile.TemporaryDirectory(prefix="scarp-alpha2-precision-") as temp:
        count = verify_midpoint_grid(compiler, Path(temp) / "grid.srp")
    print(f"PASS: {len(PROGRAMS)} exact stdout files, {len(INVALID)} atomic runtime diagnostics, "
          f"{count} binary64 median/quantile comparisons.")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--compiler", type=Path, required=True)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--archive", type=Path, help="verified official Linux x64 tarball")
    mode.add_argument("--compiler-source", type=Path, help="clean exact source checkout")
    args = parser.parse_args()
    try:
        verify(args.compiler.resolve(), args.archive, args.compiler_source)
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        print(f"FAIL: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
