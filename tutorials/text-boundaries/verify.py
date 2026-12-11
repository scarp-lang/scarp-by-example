#!/usr/bin/env python3
"""Run this workshop with the checksum-pinned public Scarp Linux package."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import subprocess
import tarfile
import tempfile

WORKSHOP = Path(__file__).resolve().parent
PIN = json.loads((WORKSHOP / "compiler-target.json").read_text(encoding="utf-8"))
EXPECTED_DIAGNOSTICS = {
    "unclosed-comment": ("E0092", (2, 1), (2, 3)),
    "unclosed-fence": ("E0002", (2, 19), (2, 23)),
}


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def unpack_pinned_executable(package, executable):
    identity = PIN["linux_x86_64_archive"]
    require(package.stat().st_size <= 8 * 1024 * 1024, "Unexpected archive size")
    content = package.read_bytes()
    require(hashlib.sha256(content).hexdigest() == identity["sha256"], "Archive SHA-256 mismatch")
    prefix = identity["name"].removesuffix(".tar.gz")
    with tarfile.open(fileobj=io.BytesIO(content), mode="r:gz") as source:
        def member(name, limit):
            item = source.getmember(f"{prefix}/{name}")
            require(item.isfile() and 0 < item.size <= limit, f"Invalid package member: {name}")
            with source.extractfile(item) as data:
                return data.read()

        info = dict(line.split("=", 1) for line in member("BUILD-INFO.txt", 4096).decode().splitlines())
        require(info.get("version") == PIN["version"] and info.get("commit") == PIN["source_commit"]
                and info.get("target") == identity["target"] and info.get("working_tree") == "clean",
                "Packaged version, commit, or platform does not match")
        executable.write_bytes(member("scarp", 16 * 1024 * 1024))
        executable.chmod(0o700)


def invoke(compiler, *args):
    return subprocess.run([str(compiler), *map(str, args)], stdin=subprocess.DEVNULL,
                          capture_output=True, timeout=15, check=False)


def byte_exact(compiler, source, wanted):
    verified = invoke(compiler, "verify", source)
    require(verified.returncode == 0 and not verified.stdout and not verified.stderr,
            f"{source.name}: static verify failed or was not silent")
    observed = invoke(compiler, "exec", source)
    require((observed.returncode, observed.stdout, observed.stderr) == (0, wanted, b""),
            f"{source.name}: execution bytes differed")


def diagnostic(compiler, source, wanted):
    for operation in ("verify", "exec"):
        observed = invoke(compiler, operation, "--diagnostic-format=json", source)
        require(observed.returncode != 0 and observed.stdout == b"",
                f"{source.name}: {operation} unexpectedly succeeded or emitted stdout")
        payload = json.loads(observed.stderr)
        location = payload["primary"]
        start, end = (location[edge] for edge in ("start", "end"))
        actual = (payload["code"], (start["line"], start["column"]), (end["line"], end["column"]))
        require(payload["schema_version"] == 1 and actual == wanted,
                f"{source.name}: unexpected diagnostic {actual!r}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--package", type=Path, required=True, help="Unmodified official Linux x64 .tar.gz")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="scarp-text-boundaries-") as workspace:
        directory = Path(workspace)
        compiler = directory / "scarp"
        unpack_pinned_executable(args.package, compiler)
        version = invoke(compiler, "--version")
        require((version.returncode, version.stdout, version.stderr)
                == (0, f"scarp {PIN['version']}\n".encode(), b""), "Executable version mismatch")
        for name in ("fenced-label", "nested-comments"):
            source = WORKSHOP / f"{name}.srp"
            byte_exact(compiler, source, source.with_suffix(".stdout").read_bytes())
        repair_suffix = {"unclosed-comment": b"*/\n", "unclosed-fence": b'"##;\n'}
        for name, wanted in EXPECTED_DIAGNOSTICS.items():
            damaged = WORKSHOP / "diagnostics" / f"{name}.srp"
            diagnostic(compiler, damaged, wanted)
            repaired = directory / f"{name}-fixed.srp"
            repaired.write_bytes(damaged.read_bytes() + repair_suffix[name])
            byte_exact(compiler, repaired, b"not emitted\n")

        width_page = directory / "near-closer.srp"
        for count in range(1, 17):
            fence = "#" * count
            body = '"'+ fence[:-1] + " not the closer\r\nभारत 🌍"
            width_page.write_bytes(f'print(r{fence}"{body}"{fence});\n'.encode())
            byte_exact(compiler, width_page, (body + "\n").encode())

        too_wide = directory / "over-wide.srp"
        fence = "#" * 17
        too_wide.write_text(f'r{fence}"body"{fence}\n', encoding="utf-8")
        diagnostic(compiler, too_wide, ("E0093", (1, 1), (1, 20)))

    print("Verified 2 workshops, 2 repaired programs, 16 fence widths with CRLF, and 3 diagnostics in verify and exec.")


if __name__ == "__main__":
    main()
