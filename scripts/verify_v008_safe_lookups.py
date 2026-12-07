#!/usr/bin/env python3
"""Run the independent Scarp v0.0.8-alpha.1 safe-lookups workshop."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
WORKSHOP = ROOT / "tutorials" / "v008-alpha1-safe-lookups"
PROGRAMS = ("calibration", "generic_lookup", "playlist")
PIN = "1fb543716cdac3ecf99d271a071c3129cfc6ab86"
VERSION = "0.0.8-alpha.1"
LINUX_SHA256 = "eba9810c7a54d2f9517f8eb1c24e3b11021ae9883b9b00a02c7c70990a1debb6"
ERRORS = {
    "boolean-array-index": ("array_get([array: 1], true);", "E0015"),
    "string-list-index": ('list_get([list: 1], "0");', "E0015"),
    "wrong-map-key": ('map_get([map: 1: true], "1");', "E0015"),
    "missing-argument": ("array_get([array: 1]);", "E0024"),
    "unconstrained-generic": (
        "pure funcra find<K, V>(items: map<K, V>, key: K) -> option<V> "
        "{ return map_get(items, key); }",
        "E0081",
    ),
}


def fixtures(folder: Path) -> dict[str, bytes]:
    metadata = json.loads((folder / "compiler-target.json").read_text(encoding="utf-8"))
    if metadata != {
        "version": VERSION,
        "source_commit": PIN,
        "release_url": f"https://github.com/scarp-lang/scarp/releases/tag/v{VERSION}",
        "linux_x86_64_binary_sha256": LINUX_SHA256,
    }:
        raise ValueError("incorrect workshop release identity")
    outputs = {}
    for suffix in (".srp", ".stdout"):
        paths = {path.stem: path for path in folder.glob("*" + suffix)}
        if paths.keys() != set(PROGRAMS):
            raise ValueError(f"unexpected {suffix} fixture inventory: {sorted(paths)}")
        for name, path in paths.items():
            data = path.read_bytes()
            data.decode("utf-8")
            if not data.endswith(b"\n") or b"\r" in data:
                raise ValueError(f"expected UTF-8 and LF: {path.name}")
            if suffix == ".stdout":
                outputs[name] = data
    return outputs


def invoke(compiler: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [str(compiler), *args], cwd=ROOT, input=b"", capture_output=True,
        timeout=30, check=False,
    )


def expect(result: subprocess.CompletedProcess, output: bytes, label: str) -> None:
    if result.returncode != 0 or result.stderr or result.stdout != output:
        raise ValueError(
            f"{label}: exit={result.returncode}, stdout={result.stdout!r}, "
            f"stderr={result.stderr!r}, expected stdout={output!r}"
        )


def expect_diagnostic(result: subprocess.CompletedProcess, code: str, label: str) -> None:
    if result.returncode != 1 or result.stdout:
        raise ValueError(f"{label}: expected exit 1 and empty stdout, got {result!r}")
    report = json.loads(result.stderr.decode("utf-8"))
    if not isinstance(report, dict) or report.get("schema_version") != 1 or report.get("code") != code:
        raise ValueError(f"{label}: expected schema 1 and {code}, got {report!r}")


def index_cases():
    """Cross-check Option values against bounds-checked Python indexing."""
    for length in range(9):
        values = [number * -97 + 321 for number in range(length)]
        literal = ", ".join(map(str, values)) or "<integer>"
        for index in [-2**31, *range(-2, length + 3), 2**31 - 1]:
            value = f"Some({values[index]})" if 0 <= index < length else "None()"
            for kind in ("array", "list"):
                yield f"assert({kind}_get([{kind}: {literal}], {index}) == new option<integer>::{value});"


def token(value) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    return json.dumps(value, ensure_ascii=False)


def map_cases():
    """Distinguish absent keys from stored zero, false or empty values."""
    regimes = (
        ("integer", "string", {-7: "cold", 0: ""}, (-7, 0, 7)),
        ("boolean", "integer", {False: 0}, (False, True)),
        ("string", "boolean", {"सेट": False, "ready": True}, ("सेट", "ready", "", "Ready")),
    )
    for key_type, value_type, samples, keys in regimes:
        for entries in (samples, {}):
            literal = ", ".join(
                f"{token(key)}: {token(value)}" for key, value in entries.items()
            ) or f"<{key_type}, {value_type}>"
            for key in keys:
                option = f"Some({token(entries[key])})" if key in entries else "None()"
                yield (
                    f"assert(map_get([map: {literal}], {token(key)}) == "
                    f"new option<{value_type}>::{option});"
                )


def check_compiler(compiler: Path, source: Path | None) -> None:
    if source is None:
        if hashlib.sha256(compiler.read_bytes()).hexdigest() != LINUX_SHA256:
            raise ValueError("use the checksum-pinned official Linux binary or supply --compiler-source")
    else:
        head = subprocess.check_output(
            ["git", "-C", str(source), "rev-parse", "HEAD"], timeout=15,
        ).decode("ascii").strip()
        if head != PIN:
            raise ValueError(f"compiler checkout is {head}, expected {PIN}")
    expect(invoke(compiler, "version"), f"scarp {VERSION}\n".encode("ascii"), "version")


def verify(compiler: Path, source: Path | None) -> None:
    outputs = fixtures(WORKSHOP)
    check_compiler(compiler, source)
    for name, output in outputs.items():
        path = str(WORKSHOP / f"{name}.srp")
        expect(invoke(compiler, "verify", path), b"", f"{name}: verify")
        expect(invoke(compiler, "exec", path), output, f"{name}: exec")
    indices = list(index_cases())
    maps = list(map_cases())
    with tempfile.TemporaryDirectory(prefix="scarp-safe-lookups-") as temporary:
        for name, (body, code) in ERRORS.items():
            path = Path(temporary) / f"{name}.srp"
            path.write_bytes((body + "\n").encode("utf-8"))
            expect_diagnostic(
                invoke(compiler, "verify", "--diagnostic-format=json", str(path)), code, name
            )
        for name, cases in (("indices", indices), ("maps", maps)):
            path = Path(temporary) / f"{name}.srp"
            path.write_bytes(("\n".join(cases) + "\n").encode("utf-8"))
            expect(invoke(compiler, "verify", str(path)), b"", f"{name}: verify")
            expect(invoke(compiler, "exec", str(path)), b"", f"{name}: oracle assertions")
    print(f"PASS: {len(outputs)} lessons, {len(ERRORS)} diagnostics, "
          f"{len(indices)} index and {len(maps)} map assertions.")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--compiler", type=Path, required=True)
    parser.add_argument("--compiler-source", type=Path,
                        help="exact source checkout for a locally built compiler")
    arguments = parser.parse_args()
    try:
        verify(arguments.compiler.resolve(), arguments.compiler_source)
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        parser.exit(1, f"FAIL: {error}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
