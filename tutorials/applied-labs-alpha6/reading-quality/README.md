# Review a small set of readings

[हिन्दी](README.hi.md) · [Applied Labs](../README.md)

## Problem

Compute a whole-number summary from only in-range readings while keeping rejected count visible.

Five fictional readings include values below and above the accepted limits 0 through 30.

## Run the project

Use Scarp **v0.0.8-alpha.6** and run these commands from this directory. No package download, account, or live service is used.

```text
scarp verify .
scarp run .
scarp test --require-tests .
```

Compare the printed lines with [the expected output](expected.stdout). A successful type check alone does not prove the rules.

## Rules to preserve

- The lower and upper bounds are inclusive and must be ordered.
- Only accepted readings contribute to the sum, even if a rejected value is numerically large.
- Return the accepted count and total so downstream callers can decide whether division makes sense.
- A missing average is distinct from a valid numeric average equal to zero.

## Walk through the sample

1. 0, 18 and 30 are accepted; -5 and 35 are rejected.

2. Their sum is 48, accepted count is three, and whole-number average is 16.

3. An inverted limit becomes an empty selection, not a divide-by-zero situation.

## Test the boundaries

- [inclusive](tests/inclusive.srp): Boundary checks demonstrate that both endpoints are included in the accepted set.

- [mean-presence](tests/mean-presence.srp): The presence flag separates valid zero from an unavailable average.

## Extend the project

1. Pass five values outside the range and confirm your caller prints no average.

2. Use a valid zero-only input to distinguish a zero mean from no mean.

3. Generalize to a dynamic list but preserve the explicit missing-average outcome.

## Reading the files

- [`src/domain.srp`](src/domain.srp) owns decisions and their documented return values.
- [`src/main.srp`](src/main.srp) feeds fixed data to the domain and prints the report.
- [`scarp.project`](scarp.project) describes the application entry and has no dependencies.

## Debugging checklist

- Verify the installed compiler before treating a syntax difference as an exercise failure.
- If a boundary test fails, check the state change and the returned value separately.
