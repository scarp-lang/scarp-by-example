#!/usr/bin/env python3
"""Exercise the existing course with an exact candidate, without changing its pin."""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPOSITORY = "https://github.com/scarp-lang/scarp.git"
VERSION = re.compile(r"[0-9]+\.[0-9]+\.[0-9]+(?:-(?:alpha|beta|rc)\.[0-9]+)?\Z")
SHA = re.compile(r"[0-9a-f]{40}\Z")
SUITES = (
    ("numbered-lessons", "verify_examples.py", False),
    ("guided-labs", "verify_guided_labs.py", False),
    ("cli-contract", "verify_cli.py", True),
    ("declarative-project", "verify_declarative_project.py", False),
    ("project-migration", "verify_project_migration.py", False),
)


class QualificationError(RuntimeError):
    pass


def validate_identity(version: str, commit: str) -> None:
    if not VERSION.fullmatch(version) or not SHA.fullmatch(commit):
        raise QualificationError("expected an exact Scarp version and lowercase 40-character commit")


def capture(args: list[str], *, cwd: Path, timeout: int) -> subprocess.CompletedProcess:
    return subprocess.run(args, cwd=cwd, stdin=subprocess.DEVNULL,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          timeout=timeout, check=False)


def checked(args: list[str], *, cwd: Path, timeout: int = 30) -> bytes:
    result = capture(args, cwd=cwd, timeout=timeout)
    if result.returncode or result.stderr:
        raise QualificationError(f"{args[0]} {args[1]} failed: exit {result.returncode}; "
                                 f"stderr={result.stderr[:1000]!r}")
    return result.stdout


def validate_release_metadata(metadata: dict, version: str) -> None:
    if (not isinstance(metadata, dict) or metadata.get("tagName") != "v" + version
            or metadata.get("isDraft") is not False
            or not isinstance(metadata.get("publishedAt"), str)
            or not metadata["publishedAt"].strip()
            or metadata.get("isPrerelease") is not ("-" in version)):
        raise QualificationError("release is unpublished, or metadata differs from the candidate")


def tag_target(output: bytes, version: str) -> str:
    """Resolve annotated tags to their peeled commit; reject ambiguous output."""
    base = f"refs/tags/v{version}"
    refs = {}
    for line in output.decode("ascii").splitlines():
        fields = line.split("\t")
        if len(fields) != 2 or not SHA.fullmatch(fields[0]):
            raise QualificationError("invalid remote tag response")
        sha, ref = fields
        if ref not in {base, base + "^{}"} or ref in refs:
            raise QualificationError("unexpected or duplicate remote tag ref")
        refs[ref] = sha
    if base not in refs:
        raise QualificationError("candidate tag is absent")
    return refs.get(base + "^{}", refs[base])


def verify_publication(version: str, commit: str) -> None:
    validate_identity(version, commit)
    raw = checked(["gh", "release", "view", "v" + version, "--repo", "scarp-lang/scarp",
                   "--json", "tagName,isDraft,isPrerelease,publishedAt"], cwd=ROOT)
    validate_release_metadata(json.loads(raw), version)
    ref = "refs/tags/v" + version
    actual = tag_target(checked(["git", "ls-remote", "--tags", REPOSITORY, ref, ref + "^{}"],
                                cwd=ROOT), version)
    if actual != commit:
        raise QualificationError(f"release tag resolves to {actual}, not {commit}")


def verify_checkout(source: Path, compiler: Path, version: str, commit: str) -> None:
    validate_identity(version, commit)
    if not source.is_dir() or not compiler.is_file():
        raise QualificationError("missing compiler checkout or binary")
    top = Path(checked(["git", "rev-parse", "--show-toplevel"], cwd=source)
               .decode("utf-8").strip()).resolve()
    if top != source:
        raise QualificationError("compiler source must be the checkout root")
    head = checked(["git", "rev-parse", "HEAD"], cwd=source).decode("ascii").strip()
    if head != commit:
        raise QualificationError(f"compiler checkout is {head}, not {commit}")
    if checked(["git", "status", "--porcelain", "--untracked-files=all"], cwd=source):
        raise QualificationError("compiler checkout is dirty")
    expected = source / "target" / "debug" / ("scarp.exe" if sys.platform == "win32" else "scarp")
    if compiler != expected.resolve():
        raise QualificationError("use the candidate checkout's target/debug/scarp executable")
    if checked([str(compiler), "version"], cwd=source) != f"scarp {version}\n".encode():
        raise QualificationError("candidate binary version mismatch")


def run_suites(compiler: Path, version: str, timeout: int) -> list[dict]:
    """Collect every suite outcome, including failures and timeouts."""
    outcomes = []
    for name, script, needs_version in SUITES:
        args = [sys.executable, str(ROOT / "scripts" / script), "--compiler", str(compiler)]
        if needs_version:
            args.extend(["--expected-version", version])
        record = {"suite": name, "status": "error", "returncode": None}
        try:
            result = capture(args, cwd=ROOT, timeout=timeout)
            record.update(status="pass" if result.returncode == 0 else "fail",
                          returncode=result.returncode,
                          stdout_tail=result.stdout[-8192:].decode("utf-8", "replace"),
                          stderr_tail=result.stderr[-8192:].decode("utf-8", "replace"))
        except subprocess.TimeoutExpired:
            record.update(status="timeout", error=f"suite exceeded {timeout} seconds")
        except OSError as error:
            record.update(error=str(error))
        outcomes.append(record)
        print(f"{name}: {record['status']}", flush=True)
    return outcomes


def qualify(source: Path, compiler: Path, version: str, commit: str,
            timeout: int, *, publication_verified: bool = False) -> dict:
    if timeout <= 0:
        raise QualificationError("suite timeout must be positive")
    verify_checkout(source, compiler, version, commit)
    before = checked(["git", "rev-parse", "HEAD"], cwd=ROOT).decode("ascii").strip()
    if checked(["git", "status", "--porcelain", "--untracked-files=no"], cwd=ROOT):
        raise QualificationError("course has uncommitted tracked changes")
    outcomes = run_suites(compiler, version, timeout)
    after = checked(["git", "rev-parse", "HEAD"], cwd=ROOT).decode("ascii").strip()
    if before != after or checked(["git", "status", "--porcelain", "--untracked-files=no"], cwd=ROOT):
        raise QualificationError("course changed during qualification")
    return {"schema_version": 1, "course_commit": before, "candidate_version": version,
            "candidate_commit": commit, "publication_verified": publication_verified,
            "platform": sys.platform, "suites": outcomes,
            "passed": ([row["suite"] for row in outcomes] == [name for name, _, _ in SUITES]
                       and all(row["status"] == "pass" for row in outcomes))}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", required=True)
    parser.add_argument("--commit", required=True)
    parser.add_argument("--compiler-source", type=Path)
    parser.add_argument("--compiler", type=Path)
    parser.add_argument("--report", type=Path)
    parser.add_argument("--suite-timeout", type=int, default=300)
    parser.add_argument("--check-publication", action="store_true")
    parser.add_argument("--publication-only", action="store_true")
    args = parser.parse_args(argv)
    try:
        validate_identity(args.version, args.commit)
        if args.publication_only or args.check_publication:
            verify_publication(args.version, args.commit)
            print("Published release and exact tag verified")
            # Do not forward the release API token to compiler subprocesses.
            os.environ.pop("GH_TOKEN", None)
            os.environ.pop("GITHUB_TOKEN", None)
        if args.publication_only:
            return 0
        if not all((args.compiler_source, args.compiler, args.report)):
            raise QualificationError("compiler source, compiler and report are required")
        report = args.report.resolve()
        if report.suffix != ".json":
            raise QualificationError("report must have a .json extension")
        # Never overwrite an existing report or a tracked fixture.
        if report.exists():
            raise QualificationError("report already exists; choose a fresh path")
        result = qualify(args.compiler_source.resolve(), args.compiler.resolve(),
                         args.version, args.commit, args.suite_timeout,
                         publication_verified=args.check_publication)
        with report.open("x", encoding="utf-8", newline="\n") as handle:
            json.dump(result, handle, ensure_ascii=False, indent=2)
            handle.write("\n")
        return 0 if result["passed"] else 1
    except (QualificationError, OSError, ValueError, subprocess.TimeoutExpired) as error:
        print(f"qualification blocked: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
