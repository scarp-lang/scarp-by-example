#!/usr/bin/env python3
"""Replay the samples and compare extra dyadic grids to an exact oracle."""

from fractions import Fraction
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent


def run(compiler, *arguments):
    return subprocess.run(
        [compiler, *arguments], cwd=ROOT, stdin=subprocess.DEVNULL,
        capture_output=True, timeout=15, check=False,
    )


def require(condition, detail):
    if not condition:
        raise SystemExit(detail)


def successful(result, label):
    require(result.returncode == 0 and not result.stderr, f"{label}: {result!r}")
    return result.stdout


def vector(values):
    return "[" + ",".join(f"{value}.0" for value in values) + "]"


def check_generated_cases(compiler):
    inputs = list(product((1, 2, 4), (1, 2, 4), (-2, 0, 2), (-3, 1, 3)))
    source, expected = [], []
    for first_width, next_width, initial, final in inputs:
        time = [0, first_width, first_width + next_width]
        reading = [initial, -1, final]
        sums, slopes = [Fraction(0)], []
        for index, width in enumerate((first_width, next_width)):
            before, after = reading[index:index + 2]
            slopes.append(Fraction(after - before, width))
            sums.append(sums[-1] + Fraction(width * (before + after), 2))
        expected.extend((slopes, sums, sums[-1]))
        for builtin in ("sample_slopes", "sample_cumulative_area", "sample_area"):
            source.append(f"print({builtin}({vector(time)},{vector(reading)}));")
    with TemporaryDirectory() as directory:
        script = Path(directory) / "dyadic-oracle.srp"
        script.write_text("\n".join(source) + "\n", encoding="utf-8")
        output = successful(run(compiler, "exec", str(script)), "dyadic oracle")
    actual = [
        json.loads(line, parse_float=Fraction, parse_int=Fraction)
        for line in output.decode("utf-8").splitlines()
    ]
    require(len(actual) == len(expected), "oracle returned wrong number of lines")
    for index, (value, reference) in enumerate(zip(actual, expected)):
        require(value == reference, f"case {inputs[index // 3]}: {value} != {reference}")
    return len(inputs)


def main():
    if len(sys.argv) != 2:
        raise SystemExit("usage: python verify.py /path/to/scarp")
    compiler = str(Path(sys.argv[1]).resolve())
    metadata = json.loads((ROOT / "compiler-target.json").read_text(encoding="utf-8"))
    version = successful(run(compiler, "--version"), "version").strip()
    require(version == f"scarp {metadata['version']}".encode(), f"unexpected version: {version!r}")

    for source in ("irregular-grid.srp", "duplicate-grid.srp"):
        require(successful(run(compiler, "verify", source), source) == b"",
                f"{source}: static verification was not silent")
    output = successful(run(compiler, "exec", "irregular-grid.srp"), "positive example")
    require(output == (ROOT / "irregular-grid.stdout").read_bytes(), "stdout differs")
    invalid = run(compiler, "exec", "duplicate-grid.srp")
    require(
        invalid.returncode != 0 and not invalid.stdout
        and invalid.stderr.startswith(b"error[E0034]: sample coordinates must be strictly increasing"),
        f"unexpected diagnostic: {invalid!r}",
    )
    count = check_generated_cases(compiler)
    print(f"Verified the workshop, duplicate-coordinate diagnostic and {count} exact grids.")


if __name__ == "__main__":
    main()
