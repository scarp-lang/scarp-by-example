#!/usr/bin/env python3
"""Verify independent applied labs with the published Scarp interpreter."""
from __future__ import annotations

import argparse
import json
import re
import subprocess
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TRACK = ROOT / "tutorials" / "applied-labs-alpha6"
VERSION = "0.0.8-alpha.6"
MAX_PROJECTS = 32
MAX_PROJECT_FILES = 24
MAX_FILE_BYTES = 128 * 1024
MAX_OUTPUT_BYTES = 8192
IDENT = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
SOURCE = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\.srp")


@dataclass(frozen=True)
class Example:
    key: str
    path: Path
    expected: bytes
    tests: tuple[str, ...]


class LabFailure(RuntimeError):
    """A fixture, project or compiler contract could not be verified."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise LabFailure(message)


def read_utf8(path: Path, limit: int = MAX_FILE_BYTES, *, allow_empty: bool = False) -> bytes:
    require(not path.is_symlink() and path.is_file(), f"Missing regular file: {path}")
    require(path.stat().st_size <= limit, f"File exceeds its checked size budget: {path}")
    body = path.read_bytes()
    try:
        body.decode("utf-8")
    except UnicodeDecodeError as problem:
        raise LabFailure(f"File is not strict UTF-8: {path}") from problem
    require(len(body) <= limit, f"File grew while reading: {path}")
    require(b"\r" not in body and (allow_empty or bool(body)), f"Expected an LF fixture: {path}")
    require(not body.startswith(b"\xef\xbb\xbf"), f"Unexpected BOM: {path}")
    if body:
        require(body.endswith(b"\n"), f"Missing final LF: {path}")
    return body


def manifest_body(key: str) -> bytes:
    return (
        f'project "{key}" {{\n'
        '    version: "0.1.0"\n'
        '    entry: "src/main.srp"\n'
        '    type: "application"\n'
        "    dependencies {}\n"
        "}\n"
    ).encode()


def inspect_project(folder: Path) -> Example:
    key = folder.name
    require(IDENT.fullmatch(key) is not None, f"Invalid lab name: {key}")
    require(folder.is_dir() and not folder.is_symlink(), f"Not a regular lab directory: {folder}")
    expected_layout = {"src", "tests", "scarp.project", "expected.stdout", "README.md", "README.hi.md"}
    require({p.name for p in folder.iterdir()} == expected_layout, f"Unexpected project layout: {key}")
    require(read_utf8(folder / "scarp.project") == manifest_body(key), f"Manifest drift: {key}")
    for name in ("README.md", "README.hi.md"):
        text = read_utf8(folder / name)
        require(VERSION.encode() in text, f"Guide lacks exact compiler version: {key}/{name}")
    expected = read_utf8(folder / "expected.stdout", MAX_OUTPUT_BYTES, allow_empty=True)
    inventory = []
    for name in ("src", "tests"):
        sub = folder / name
        require(not sub.is_symlink() and sub.is_dir(), f"Invalid lab source/test directory: {sub}")
        files = sorted(sub.iterdir())
        require(1 <= len(files) <= MAX_PROJECT_FILES, f"Unexpected file count: {sub}")
        for path in files:
            require(SOURCE.fullmatch(path.name) is not None, f"Unexpected source file: {path}")
            read_utf8(path)
        if name == "tests":
            inventory = [f"tests/{path.name}" for path in files]
        else:
            require("main.srp" in {file.name for file in files}, f"No entrypoint: {key}")
    require(len(inventory) >= 2, f"Include independent happy-path and boundary tests: {key}")
    return Example(key, folder, expected, tuple(inventory))


def run(compiler: Path, cwd: Path, *args: str) -> bytes:
    try:
        result = subprocess.run([str(compiler), *args], cwd=cwd, stdin=subprocess.DEVNULL,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=20,
                                check=False)
    except subprocess.TimeoutExpired as error:
        raise LabFailure(f"{cwd.name}: {args!r} timed out") from error
    require(result.returncode == 0, f"{cwd.name}: {args!r} exited {result.returncode}; {result.stderr[:512]!r}")
    require(not result.stderr, f"{cwd.name}: unexpected stderr {result.stderr[:512]!r}")
    require(len(result.stdout) <= MAX_FILE_BYTES, f"{cwd.name}: unexpectedly large output")
    return result.stdout


def require_json(data: bytes, context: str) -> dict:
    """Accept only one object under the pinned v1 CLI schema."""

    def unique_fields(pairs: list[tuple[str, object]]) -> dict:
        result = {}
        for field, value in pairs:
            require(field not in result, f"{context}: duplicate field {field!r}")
            result[field] = value
        return result

    try:
        value = json.loads(data.decode("utf-8"), object_pairs_hook=unique_fields)
    except (UnicodeDecodeError, ValueError) as error:
        raise LabFailure(f"{context}: invalid UTF-8 JSON report") from error
    require(type(value) is dict, f"{context}: report is not an object")
    version = value.get("schema_version")
    require(type(version) is int and version == 1, f"{context}: unexpected schema version")
    return value


def verify_metadata(data: bytes, key: str) -> None:
    context = f"{key}: project info"
    report = require_json(data, context)
    expected = {
        "name": key,
        "version": "0.1.0",
        "type": "application",
        "entry": "src/main.srp",
        "manifest": "scarp.project",
        "format": "v2",
    }
    for field, value in expected.items():
        require(report.get(field) == value, f"{context}: unexpected {field}")


def verify_test_report(data: bytes, example: Example, mode: str) -> None:
    context = f"{example.key}: test {mode}"
    require(mode in ("list", "run"), f"{context}: unexpected validation mode")
    report = require_json(data, context)
    require(report.get("mode") == mode, f"{context}: unexpected report mode")
    expectations = {
        "discovered": len(example.tests),
        "passed": len(example.tests) if mode == "run" else 0,
        "failed": 0,
    }
    for field, value in expectations.items():
        actual = report.get(field)
        require(type(actual) is int and actual == value, f"{context}: unexpected {field}: {actual!r}")
    rows = report.get("tests")
    require(isinstance(rows, list) and len(rows) == len(example.tests), f"{context}: unexpected test rows")
    required_status = "passed" if mode == "run" else "discovered"
    paths = []
    for row in rows:
        require(isinstance(row, dict), f"{context}: invalid test row")
        name = row.get("path")
        require(isinstance(name, str), f"{context}: missing relative test path")
        name = name.replace(chr(92), "/")
        require(name in example.tests, f"{context}: unknown test path: {name!r}")
        require(row.get("status") == required_status, f"{context}: unexpected status for {name}")
        paths.append(name)
    require(tuple(sorted(paths)) == example.tests, f"{context}: incomplete or duplicated test inventory")


def verify_catalog(track: Path, projects: list[Path]) -> None:
    catalog = read_utf8(track / "README.md").decode()
    expected_links = {
        f"{project.name}/{file}"
        for project in projects
        for file in ("README.md", "README.hi.md")
    }
    entries = re.findall(r"\]\(([a-z0-9-]+/README(?:\.hi)?\.md)\)", catalog)
    require(len(entries) == len(set(entries)), "Applied lab index repeats a guide")
    actual = set(entries)
    missing = ", ".join(sorted(expected_links - actual))
    unknown = ", ".join(sorted(actual - expected_links))
    require(actual == expected_links, f"Applied lab index mismatch; missing: {missing}; unknown: {unknown}")


def verify_project(compiler: Path, example: Example) -> int:
    folder = example.path
    run(compiler, folder, "verify", ".")
    explicit = run(compiler, folder, "run", ".")
    implicit = run(compiler, folder, "exec")
    require(explicit == example.expected, f"{example.key}: launched output differs: {explicit[:512]!r}")
    require(implicit == example.expected, f"{example.key}: implicit exec output differs: {implicit[:512]!r}")
    verify_metadata(run(compiler, folder, "project", "info", "--json", "."), example.key)
    verify_test_report(run(compiler, folder, "test", "--list", "--json", "."), example, "list")
    verify_test_report(run(compiler, folder, "test", "--require-tests", "--json", "."), example, "run")
    return len(example.tests)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("compiler", type=Path, help="checksum-verified published Scarp executable")
    parser.add_argument("--only", metavar="NAME", action="append", help="verify exactly the selected lab(s)")
    args = parser.parse_args()
    compiler = args.compiler.resolve()
    require(compiler.is_file() and not compiler.is_symlink(), "Pass the verified release executable path.")
    require(run(compiler, ROOT, "version").strip() == f"scarp {VERSION}".encode(), "Wrong Scarp compiler version.")
    projects = sorted(p for p in TRACK.iterdir() if p.is_dir())
    require(1 <= len(projects) <= MAX_PROJECTS, "Applied track project count out of range.")
    verify_catalog(TRACK, projects)
    selected = set(args.only or (project.name for project in projects))
    require(selected <= {project.name for project in projects}, "Unknown selected lab.")
    checks = 0
    for project in projects:
        if project.name in selected:
            item = inspect_project(project)
            checks += verify_project(compiler, item)
            print(f"PASS {project.name}: static check, exact explicit/implicit run, {len(item.tests)} discovered/executed tests")
    print(f"Verified {len(selected)} applied labs and {checks} project tests on Scarp {VERSION}.")


if __name__ == "__main__":
    main()
