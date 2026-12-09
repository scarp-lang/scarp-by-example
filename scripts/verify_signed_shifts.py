#!/usr/bin/env python3
"""Verify the optional signed-shifts example with the pinned Scarp compiler."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from verify_examples import ROOT, VerificationError, verify_one

LESSON = ROOT / "tutorials" / "signed-shifts" / "signed-shifts.srp"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--compiler", required=True, type=Path)
    compiler = parser.parse_args().compiler.resolve()
    if not compiler.is_file():
        parser.error(f"compiler not found: {compiler}")
    try:
        verify_one(compiler, LESSON, LESSON.with_suffix(".stdout"), timeout=15)
    except (VerificationError, OSError) as error:
        print(f"FAIL: {error}", file=sys.stderr)
        return 1
    print("Verified signed right shifts and sign-bit extraction.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
