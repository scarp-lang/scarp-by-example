#!/usr/bin/env python3
"""Release-pinned executable validation for Scarp v0.0.7-alpha.5 lessons."""

from __future__ import annotations

import argparse
import hashlib
import json
import platform
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "tutorials" / "alpha7-alpha5-tensors"
PIN = "e36ad4164244742bdfea65465783e274686dacda"
VERSION = "0.0.7-alpha.5"
UPSTREAM = {
    "tensor_learning.srp": "c59d44ae7545249c8bb67d5964daf8c29b2e2650",
    "tensor_learning.stdout": "38a0ad014e3b776d73ae70f44d0a9050332661a7",
    "tensor_or_network.srp": "a37c488d5068088245e07c4808f50f9956137f59",
    "tensor_or_network.stdout": "2c719b43aed2c370a66e9fc2cd507f076026ec68",
    "lifetime_windows.srp": "46308fc65e04e266b420ca043f586b10ebcbc52b",
    "lifetime_windows.stdout": "9c579a3ddca3fc1ea49af07aec737e54c2ccc4a2",
    "native_linux_exit.srp": "63f12015c190ed379f11dc6f3633fea0b38ab8fb"
}
PROGRAMS = ("tensor_learning", "tensor_or_network", "lifetime_windows",
            "tensor_shapes", "integer_widths")
ORIGINAL = {"tensor_shapes", "integer_widths"}
NATIVE = "native_linux_exit.srp"
INVALID = {
    "tensor_wrong_shape": "bind x: tensor<float, 2, 2> = [[1.0], [2.0]];",
    "tensor_wrong_cell": "bind x: tensor<float, 1> = [1];",
    "tensor_scalar_index": "print([tensor: <float> 1.0][0]);",
    "tensor_wrong_axis": "print(tensor_sum_axis([tensor: <float, 1> [1.0]], 1));",
    "integer_mixed_width": "print(to_i8(1) + to_u8(1));",
}


def git_blob(data: bytes) -> str:
    return hashlib.sha1(f"blob {len(data)}\0".encode("ascii") + data).hexdigest()


def check_inventory(folder: Path = FOLDER) -> None:
    manifest = json.loads((folder / "compiler-target.json").read_text(encoding="utf-8"))
    expected = {
        "version": VERSION,
        "release_tag": "v" + VERSION,
        "source_commit": PIN,
        "status": "prerelease",
        "release_url": "https://github.com/scarp-lang/scarp/releases/tag/v" + VERSION,
        "upstream_blobs": UPSTREAM,
        "original_lessons": sorted(ORIGINAL),
        "executable_examples": list(PROGRAMS),
        "native_executable": NATIVE,
    }
    if manifest != expected:
        raise ValueError("unexpected compiler release manifest")
    expected_source = {name + ".srp" for name in PROGRAMS} | {NATIVE}
    expected_stdout = {name + ".stdout" for name in PROGRAMS}
    for pattern, names in (("*.srp", expected_source), ("*.stdout", expected_stdout)):
        found = {p.name for p in folder.glob(pattern)}
        if found != names:
            raise ValueError(f"{pattern} inventory mismatch: {sorted(found ^ names)}")
    for path in folder.iterdir():
        if path.is_symlink():
            raise ValueError(f"symlink not accepted: {path.name}")
    for name in expected_source | expected_stdout:
        raw = (folder / name).read_bytes()
        raw.decode("utf-8")
        if not raw.endswith(b"\n") or b"\r\n" in raw:
            raise ValueError(f"expected UTF-8 LF file: {name}")
    for name, sha in UPSTREAM.items():
        if git_blob((folder / name).read_bytes()) != sha:
            raise ValueError(f"upstream blob mismatch: {name}")


def execute(compiler: Path, *args: str, timeout: int = 45) -> subprocess.CompletedProcess[bytes]:
    return subprocess.run([str(compiler), *args], cwd=ROOT, input=b"",
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          check=False, timeout=timeout)


def expect_success(result: subprocess.CompletedProcess[bytes],
                   expected: bytes, label: str) -> None:
    if result.returncode != 0 or result.stdout != expected or result.stderr:
        raise ValueError(f"{label}: exit={result.returncode}, "
                         f"stdout={result.stdout!r}, stderr={result.stderr!r}")


def expect_diagnostic(result: subprocess.CompletedProcess[bytes], label: str) -> str:
    if result.returncode != 1 or result.stdout:
        raise ValueError(f"{label}: expected exit 1, no stdout")
    try:
        report = json.loads(result.stderr.decode("utf-8"))
    except (UnicodeError, json.JSONDecodeError) as error:
        raise ValueError(f"{label}: invalid diagnostic JSON") from error
    if (not isinstance(report, dict) or report.get("schema_version") != 1
            or not isinstance(report.get("code"), str)
            or not re.fullmatch(r"E[0-9]{4}", report["code"])):
        raise ValueError(f"{label}: invalid schema/code: {report!r}")
    return report["code"]


def validate_source_snapshot(compiler_source: Path, folder: Path = FOLDER) -> None:
    head = subprocess.check_output(
        ["git", "-C", str(compiler_source), "rev-parse", "HEAD"], timeout=15,
    ).decode("ascii").strip()
    if head != PIN:
        raise ValueError(f"compiler checkout is {head}, expected {PIN}")
    for name in UPSTREAM:
        origin = (compiler_source / "examples" / name).read_bytes()
        if origin != (folder / name).read_bytes():
            raise ValueError(f"source checkout differs: {name}")


def verify(compiler: Path, compiler_source: Path, *,
           linux_native: bool | None = None) -> None:
    check_inventory()
    validate_source_snapshot(compiler_source)
    expect_success(execute(compiler, "version"), f"scarp {VERSION}\n".encode(), "version")
    for name in PROGRAMS:
        source = (FOLDER / f"{name}.srp").resolve()
        output = (FOLDER / f"{name}.stdout").read_bytes()
        expect_success(execute(compiler, "verify", str(source)), b"", f"{name} verify")
        expect_success(execute(compiler, "exec", str(source)), output, f"{name} exec")
    with tempfile.TemporaryDirectory(prefix="scarp-alpha5-neg-") as temp:
        for name, body in INVALID.items():
            source = Path(temp) / f"{name}.srp"
            source.write_bytes((body + "\n").encode("utf-8"))
            expect_diagnostic(execute(compiler, "verify", "--diagnostic-format=json",
                                      str(source)), name)
    if linux_native is None:
        linux_native = sys.platform.startswith("linux") and platform.machine().lower() in ("x86_64", "amd64")
    if linux_native:
        with tempfile.TemporaryDirectory(prefix="scarp-alpha5-native-") as temp:
            executable = Path(temp) / "scarp-exit"
            source = (FOLDER / NATIVE).resolve()
            command = execute(compiler, "native-exe", "linux-x86_64", "1000", "4096",
                              str(source), "-o", str(executable))
            if command.returncode or not executable.is_file():
                raise ValueError(f"native-exe: {command.returncode} {command.stderr!r}")
            outcome = subprocess.run([str(executable)], cwd=ROOT, input=b"",
                                     stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                     check=False, timeout=15)
            if outcome.returncode != 45 or outcome.stdout or outcome.stderr:
                raise ValueError(f"native executable exit/output differs: {outcome!r}")
    print(f"PASS: {len(PROGRAMS)} interpreted examples, {len(INVALID)} diagnostics"
          + (", Linux native executable." if linux_native else "."))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--compiler", required=True, type=Path)
    parser.add_argument("--compiler-source", required=True, type=Path)
    args = parser.parse_args()
    try:
        verify(args.compiler.resolve(), args.compiler_source.resolve())
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        print(f"FAIL: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
