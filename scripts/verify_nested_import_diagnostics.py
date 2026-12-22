"""Run the nested-import tutorial against a caller-supplied Scarp binary."""

import argparse
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

FIXTURE = Path(__file__).resolve().parents[1] / "tutorials" / "nested-import-diagnostics"


def require(condition, detail):
    if not condition:
        raise RuntimeError(detail)


def verify(compiler):
    with tempfile.TemporaryDirectory(prefix="scarp tutorial ") as temporary:
        work = Path(temporary) / "fixture"
        shutil.copytree(FIXTURE, work)
        entry = work / "main.srp"
        middle = work / "modules" / "middle.srp"
        helper = work / "modules" / "value.srp"

        def invoke(command):
            return subprocess.run(
                [str(compiler), command, "--diagnostic-format=json", str(entry)],
                cwd=temporary, capture_output=True, encoding="utf-8", timeout=15,
            )

        def positive(command):
            result = invoke(command)
            expected = "42\n" if command == "exec" else ""
            require(
                (result.returncode, result.stdout, result.stderr) == (0, expected, ""),
                f"{command} should succeed: {result}",
            )

        positive("check")
        positive("exec")
        helper.rename(helper.with_suffix(".disabled"))
        for command in ("check", "exec"):
            result = invoke(command)
            require(result.returncode == 1 and not result.stdout, f"{command}: {result}")
            diagnostic = json.loads(result.stderr)
            require(diagnostic.get("schema_version") == 1, diagnostic)
            require(diagnostic.get("code") == "E0038", diagnostic)
            primary = diagnostic["primary"]
            require(Path(primary["path"]).name == middle.name, diagnostic)
            require(primary["start"] == {"line": 1, "column": 8}, diagnostic)
            require(
                any(
                    item["message"] == "imported from here"
                    and Path(item["location"]["path"]).name == entry.name
                    and item["location"]["start"] == {"line": 1, "column": 8}
                    for item in diagnostic["related"]
                ),
                diagnostic,
            )
        helper.with_suffix(".disabled").rename(helper)
        positive("exec")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--compiler", required=True, type=Path)
    verify(parser.parse_args().compiler.resolve(strict=True))
    print("PASS: check, exec, missing transitive import for each command, and repaired exec")
