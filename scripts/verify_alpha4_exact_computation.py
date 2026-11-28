#!/usr/bin/env python3
"""Verify pinned Scarp alpha.4 examples, diagnostics and mathematical oracles."""
from __future__ import annotations
import argparse
import json
import math
from pathlib import Path
import random
import re
import subprocess
import tempfile
import sys

ROOT = Path(__file__).resolve().parents[1]
WORKSHOP = ROOT / "tutorials" / "alpha4-exact-computation"
PIN = "e620bdcb512fbe909b08f1b4cc625865e4cdf339"
VERSION = "0.0.7-alpha.4"
STEMS = (
    "01-sequences", "02-combinatorics", "03-digit-inspection", "04-roots",
    "05-prime-search", "06-decimal-symmetry", "07-modular-arithmetic",
    "08-partial-generic-context", "09-nested-aggregate-locals",
)
GENERIC = (
    "pure funcra blank<T>() -> list<T> { return [list: <T>]; }\n"
    "pure funcra keep<T,U: Numeric>(items: list<T>, tag: U) -> list<T> { return items; }\n"
)
FAILURES = (
    ("exec", 'print(bigint_fibonacci(-1));', "E0034", ()),
    ("exec", 'print(bigint_binomial(5,6));', "E0034", ()),
    ("exec", 'print(bigint_permutation(5,-1));', "E0034", ()),
    ("exec", 'print(bigint_root(bigint("8"),0));', "E0034", ()),
    ("exec", 'print(bigint_root(bigint("-8"),3));', "E0034", ()),
    ("exec", 'print(bigint_log2(bigint("0")));', "E0034", ()),
    ("exec", 'print(bigint_mod_inverse(bigint("2"),bigint("4")));', "E0034", ()),
    ("exec", 'print(bigint_factorial(100));', "E0052", ("--max-bigint-digits", "100")),
    ("exec", 'print(bigint_next_prime(bigint("1000000")));', "E0017", ("--max-steps", "30")),
    ("verify", GENERIC + "bind items = keep(blank(), 2);", "E0086", ()),
    ("verify", GENERIC + "bind items: list<integer> = keep(blank(), true);", "E0086", ()),
    ("verify", GENERIC + "bind items: list<integer> = keep(blank::<boolean>(), 2);", "E0015", ()),
)


class WorkshopError(Exception):
    pass


def read_fixture(path):
    if path.is_symlink() or not path.is_file():
        raise WorkshopError(f"not a regular file: {path}")
    with path.open("rb") as stream:
        data = stream.read(65537)
    if not data or len(data) > 65536 or not data.endswith(b"\n"):
        raise WorkshopError(f"invalid fixture length or final newline: {path}")
    if b"\r" in data or b"\0" in data or data.startswith(b"\xef\xbb\xbf"):
        raise WorkshopError(f"invalid fixture encoding: {path}")
    data.decode("utf-8")
    return data


def inventory(workshop):
    target = json.loads(read_fixture(workshop / "compiler-target.json"))
    expected = dict(version=VERSION, release_tag="v"+VERSION, source_commit=PIN,
                    release_url="https://github.com/scarp-lang/scarp/releases/tag/v"+VERSION,
                    status="prerelease")
    if target != expected:
        raise WorkshopError("immutable compiler metadata mismatch")
    names = {stem+"."+ext for stem in STEMS for ext in ("srp", "stdout")}
    actual = {p.relative_to(workshop).as_posix() for p in workshop.rglob("*")
              if p.suffix in (".srp", ".stdout", ".stdin")}
    if names != actual:
        raise WorkshopError(f"fixture inventory mismatch: {names ^ actual}")
    for name in sorted(names):
        read_fixture(workshop / name)


def run(argv, cwd, timeout):
    try:
        return subprocess.run(argv, cwd=cwd, input=b"", capture_output=True,
                              timeout=timeout, check=False)
    except subprocess.TimeoutExpired as error:
        raise WorkshopError(f"command timeout: {argv}") from error


def success(result, expected, label):
    if result.returncode != 0 or result.stderr or result.stdout != expected:
        raise WorkshopError(f"{label}: exit={result.returncode}, stdout={result.stdout!r}, "
                            f"stderr={result.stderr!r}, expected={expected!r}")


def failure(result, code, label):
    codes = set(re.findall(rb"\bE[0-9]{4}\b", result.stderr))
    if not result.returncode or result.stdout or code.encode("ascii") not in codes:
        raise WorkshopError(f"{label}: expected atomic {code}, got {result}")


def trunc_divmod(a, b):
    q = abs(a) // abs(b)
    if (a < 0) != (b < 0):
        q = -q
    return q, a - q*b


def fib(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a+b
    return a


def root(n, k):
    low, high = 0, 1
    while high**k <= n:
        high *= 2
    while high-low > 1:
        mid = (low+high)//2
        if mid**k <= n:
            low = mid
        else:
            high = mid
    return low


def prime(n):
    return n >= 2 and all(n % d for d in range(2, math.isqrt(n)+1))


def next_prime(n):
    n = max(2, n+1)
    while not prime(n):
        n += 1
    return n


def big(n):
    return f'bigint("{n}")'


def vectors():
    """Yield expression, expected line and optional preparation statement."""
    rng = random.Random(0x53434152)
    pairs = [(0, 7), (-1, 9), (1, -9), (-17, -5), (10**27+1, -97),
             (-(10**27+1), 97)]
    pairs += [(rng.randrange(-10**32, 10**32), rng.choice((-1, 1))*rng.randrange(1, 10**12))
              for _ in range(12)]
    for i, (a,b) in enumerate(pairs):
        x,y = big(a),big(b)
        q,r = trunc_divmod(a,b)
        for op, value in (("+",a+b),("-",a-b),("*",a*b),("/",q),("%",r)):
            yield f"{x} {op} {y}", str(value), ""
        for index, value in enumerate((q,r)):
            name = f"parts_{i}_{index}"
            yield f"{name}[{index}]", str(value), f"bind {name} = bigint_divmod({x},{y});"
        yield f"bigint_gcd({x},{y})", str(math.gcd(a,b)), ""
        yield f"bigint_lcm({x},{y})", str(math.lcm(a,b)), ""
    for n in (0,1,2,9,10,20,50,100,150,200):
        yield f"bigint_fibonacci({n})", str(fib(n)), ""
        if n <= 50:
            yield f"bigint_factorial({n})", str(math.factorial(n)), ""
            for k in sorted({0,n//2,n}):
                yield f"bigint_binomial({n},{k})", str(math.comb(n,k)), ""
                yield f"bigint_permutation({n},{k})", str(math.perm(n,k)), ""
    for k in (2,3,5,7):
        for n in (0,1,2,9,13**k-1,13**k,13**k+1):
            yield f"bigint_root({big(n)},{k})", str(root(n,k)), ""
    for n in (-100,-1,0,1,2,3,4,97,99,997,1000,10000):
        yield f"bigint_is_prime({big(n)})", str(prime(n)).lower(), ""
        yield f"bigint_next_prime({big(n)})", str(next_prime(n)), ""
    for n in (0,-1,1,-1200,121,-121,1000000000,1234567890987654321,-(10**40+7)):
        digits = str(abs(n))
        for name, value in (
            ("digits",len(digits)), ("digit_sum",sum(map(int,digits))),
            ("reverse",int(digits[::-1])*(-1 if n<0 else 1)),
            ("is_palindrome",n>=0 and digits==digits[::-1]),
            ("sign",(n>0)-(n<0)), ("is_even",n%2==0),
        ):
            yield f"bigint_{name}({big(n)})", str(value).lower(), ""
    for a,e,m in ((0,0,7),(0,0,1),(-7,13,101),(11,0,97),(7,2**128,101),(-9,2**129+1,127)):
        yield f"bigint_pow_mod_big({big(a)},{big(e)},{big(m)})", str(pow(a,e,m)), ""
    for a,m in ((3,11),(-3,11),(9,13),(2,101),(-22,97)):
        yield f"bigint_mod_inverse({big(a)},{big(m)})", str(pow(a,-1,m)), ""


def render(batch):
    if not batch:
        raise WorkshopError("empty oracle batch")
    source = "".join((setup+"\n" if setup else "")+f"print({expr});\n"
                     for expr, _, setup in batch)
    expected = "".join(value+"\n" for _, value, _ in batch)
    return source.encode("ascii"), expected.encode("ascii")


def verify(compiler, compiler_source, timeout):
    inventory(WORKSHOP)
    success(run(["git","rev-parse","HEAD"], compiler_source, timeout),
            (PIN+"\n").encode("ascii"), "source commit")
    for suffix in ("srp","stdout"):
        original = compiler_source / "examples" / f"native_nested_aggregate_locals.{suffix}"
        copy = WORKSHOP / f"09-nested-aggregate-locals.{suffix}"
        if original.read_bytes() != copy.read_bytes():
            raise WorkshopError(f"upstream source mismatch: {suffix}")
    if (compiler_source/"LICENSE").read_bytes() != (WORKSHOP/"LICENSE.upstream-apache-2.0.txt").read_bytes():
        raise WorkshopError("upstream license mismatch")
    success(run([str(compiler),"version"], ROOT, timeout),
            f"scarp {VERSION}\n".encode("ascii"), "version")
    for stem in STEMS:
        path = WORKSHOP / (stem+".srp")
        success(run([str(compiler),"verify",str(path)], ROOT, timeout), b"", stem)
        success(run([str(compiler),"exec",str(path)], ROOT, timeout),
                read_fixture(path.with_suffix(".stdout")), stem)
        print("PASS",stem)
    with tempfile.TemporaryDirectory(prefix="alpha4-exact-") as folder:
        directory = Path(folder)
        for i,(stage,src,code,flags) in enumerate(FAILURES):
            path = directory / f"failure-{i}.srp"
            path.write_bytes((('print("pending");\n' if stage=="exec" else "")+src+"\n").encode())
            if stage == "exec":
                success(run([str(compiler),"verify",str(path)],directory,timeout),b"",f"negative static {i}")
            failure(run([str(compiler),stage,*flags,str(path)],directory,timeout),code,f"negative {i}")
        items = list(vectors())
        for start in range(0,len(items),16):
            source, expected = render(items[start:start+16])
            path = directory / f"oracle-{start}.srp"
            path.write_bytes(source)
            success(run([str(compiler),"verify",str(path)],directory,timeout),b"",f"oracle static {start}")
            success(run([str(compiler),"exec",str(path)],directory,timeout),expected,f"oracle output {start}")
    print(f"PASS {len(STEMS)} lessons, {len(FAILURES)} diagnostics, {len(items)} oracle cases")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--compiler",type=Path,required=True)
    parser.add_argument("--compiler-source",type=Path,required=True)
    parser.add_argument("--timeout",type=int,default=25)
    args = parser.parse_args()
    if args.timeout <= 0 or not args.compiler.is_file() or not args.compiler_source.is_dir():
        parser.error("valid compiler executable, source directory and positive timeout required")
    try:
        verify(args.compiler.resolve(),args.compiler_source.resolve(),args.timeout)
    except (WorkshopError,OSError,ValueError) as error:
        print(f"FAIL: {error}",file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
