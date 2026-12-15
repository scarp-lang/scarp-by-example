"""Replay the optional static types workshop using the pinned Scarp release."""
import argparse
import subprocess
from pathlib import Path


VERSION = b"scarp 0.0.8-alpha.4"
ROOT = Path(__file__).resolve().parent


def invoke(compiler, *args):
    return subprocess.run(
        [str(compiler), *args],
        cwd=ROOT,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        timeout=15,
        check=False,
    )


def require(result, description, stdout=b""):
    if result.returncode or result.stderr or result.stdout != stdout:
        raise SystemExit(
            f"{description}: exit={result.returncode}; "
            f"expected stdout={stdout!r}; "
            f"actual stdout={result.stdout!r}; stderr={result.stderr!r}"
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("compiler", type=Path, help="path to the Scarp v0.0.8-alpha.4 binary")
    compiler = parser.parse_args().compiler.resolve(strict=True)

    require(invoke(compiler, "version"), "wrong compiler version", VERSION + b"\n")
    require(invoke(compiler, "verify", "main.srp"), "static verification")
    require(invoke(compiler, "exec", "main.srp"), "workshop stdout", (ROOT / "main.stdout").read_bytes())

    for fixture, expected_code in (
        ("missing-binding.srp", b"E0010"),
        ("invalid-expression.srp", b"E0015"),
    ):
        rejected = invoke(compiler, "verify", fixture)
        if rejected.returncode != 1 or rejected.stdout or b"error[" + expected_code + b"]:" not in rejected.stderr:
            raise SystemExit(
                f"{fixture}: expected static diagnostic {expected_code.decode()}; "
                f"exit={rejected.returncode}; stdout={rejected.stdout!r}; stderr={rejected.stderr!r}"
            )

    print("Scarp static types workshop: version, verify, exact stdout and 2 rejection controls passed.")


if __name__ == "__main__":
    main()
