# Precision workshop: median and quantile

[हिन्दी मार्गदर्शिका](../../docs/hi/v008-alpha2-precision.md) · [Compiler prerelease and downloads](https://github.com/scarp-lang/scarp/releases/tag/v0.0.8-alpha.2)

This optional workshop targets **Scarp v0.0.8-alpha.2**, exact source
`65dd873ef80347ca31b29b2e0e7b3d798337a568`. It does not repin the numbered
course or replace its `v0.0.6-alpha.20` lesson fixtures. The site is static;
run the examples on your computer with the indicated compiler.

## Tiny midpoints

In binary64, the smallest positive subnormal unit is (2^{-1074}). Its
shortest round-tripping print form is `5e-324`; two units print as `1e-323`.
These spellings are not exact base-ten identities. Think in integer counts
of the binary unit instead.

Print the median and 0.5 quantile of units 1 and 2. The mathematical midpoint
is 1.5 units. Exactly halfway between adjacent representations, binary64
rounds to the **even** retained integer (2 here). Units 2 and 3 also meet
at a midpoint that rounds to 2, not 3. The example's 0.25 and 0.75 quantiles
on three elements both land at half-ranks: the rank is
`fraction × (length − 1)`. Sorting for the query leaves the original vector
unchanged. Negative midpoint ties follow the same rule.

## Large midpoints

The two largest adjacent finite positives can be averaged without an
infinite intermediate. The example prints Boolean equalities rather than
hundreds of digits; the first comparison checks against the
even finite neighbour. It also demonstrates symmetric cancellation and
that the endpoint quantiles select the visible minimum and maximum.
These samples are tests of the midpoint path, not a claim that every
non-midpoint interpolation is exactly rounded.

## Run and inspect a diagnostic

From the repository root:

```sh
scarp verify tutorials/v008-alpha2-precision/tiny-midpoints.srp
scarp exec tutorials/v008-alpha2-precision/tiny-midpoints.srp
scarp exec tutorials/v008-alpha2-precision/large-midpoints.srp
scarp exec --diagnostic-format=json tutorials/v008-alpha2-precision/diagnostics/rank.srp
```

The last file is well typed, but executing it rejects 1.25 with `E0034`
on the second argument; valid fractions range from 0 through 1. The empty
vector fixture also produces `E0034`, this time on the first argument.
Both place a print before the failing operation and check that no earlier
stdout is released. Their static verification succeeds; runtime domain
checks are not a type system exception.

To compare exact stdout and diagnostics, use the strict verifier from this
repository. With the official Linux x64 archive and its extracted binary:

```sh
python scripts/verify_v008_alpha2_precision.py --compiler /path/to/scarp \
  --archive /path/to/scarp-0.0.8-alpha.2-x86_64-unknown-linux-gnu.tar.gz
```

Or, when building from the exact clean Scarp source, pass its checkout via
`--compiler-source /path/to/scarp-source` instead. The workshop's CI proposal
uses separate Linux, Windows and macOS source builds; no target is silently
substituted.
