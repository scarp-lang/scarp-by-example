"""Validate this tutorial with the exact published native CLI."""
import json
from pathlib import Path
import subprocess
import sys

directory = Path(__file__).resolve().parent
compiler = sys.argv[1] if len(sys.argv) > 1 else "scarp"

def run(*args):
    return subprocess.run([compiler, *args], cwd=directory, capture_output=True,
                          check=False, timeout=10)

def diagnostic(command, name, code):
    process = run(command, "--diagnostic-format=json", name)
    assert process.returncode == 1 and process.stdout == b""
    data = json.loads(process.stderr)
    assert (data["schema_version"], data["code"], data["span_encoding"],
            data["column_encoding"], data["position_base"]) == (
            1, code, "utf-8-bytes", "unicode-scalar", 1)
    assert Path(data["primary"]["path"]).name == name
    return data

version = run("--version")
assert version.returncode == 0 and version.stdout.strip() == b"scarp 0.0.8-alpha.9"
mismatch = diagnostic("verify", "type-error.srp", "E0015")
span = mismatch["primary"]["span"]
assert span == [24, 31]
assert (directory / "type-error.srp").read_bytes()[span[0]:span[1]].decode("utf-8") == '"caf\u00e9"'
assert mismatch["primary"]["start"] == {"line": 1, "column": 25}
assert mismatch["primary"]["end"] == {"line": 1, "column": 31}
assert mismatch["related"]
verified = run("verify", "--diagnostic-format=json", "runtime-error.srp")
assert (verified.returncode, verified.stdout, verified.stderr) == (0, b"", b"")
diagnostic("exec", "runtime-error.srp", "E0008")
fixed = run("exec", "fixed.srp")
assert (fixed.returncode, fixed.stdout.splitlines(), fixed.stderr) == (0, [b"4"], b"")
print("alpha.9 diagnostic triage: all four cases passed")
