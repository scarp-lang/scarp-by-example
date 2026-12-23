# Bounded inspection rechecks

[हिन्दी](README.hi.md) · [Applied Labs](../README.md)

## Problem

Model an inspection schedule that stops after success, after a fixed number of failed checks, or after an unknown observation. History records the first terminal decision.

A fictional greenhouse sensor may be rechecked at most three times. A late pass after closing the review window must not rewrite the already recorded decision.

## Run the project

Use Scarp **v0.0.8-alpha.6** and run these commands from this directory. No package download, account, or live service is used.

```text
scarp verify .
scarp run .
scarp test --require-tests .
```

Compare the printed lines with [the expected output](expected.stdout). A successful type check alone does not prove the rules.

## Rules to preserve

- Only `pass` and `fail` are definite observations; any other label is an unresolved terminal outcome.
- An admitted inspection starts with one allowed attempt or more, bounded at ten by this contract.
- Attempts after the first terminal state do not count as inspected and cannot change status.

## Walk through the sample

1. A fail, then pass, then fail gives pass after two observations. The last fail is ignored.

2. Two failures under a two-attempt policy close the sequence. Its later pass cannot override it.

3. The unresolved observation consumes a read but does not become an ordinary failure.

## Test the boundaries

- [terminal-order](tests/terminal-order.srp): Shows that a pass at the last valid attempt differs from a pass after the limit.

- [bad-and-empty](tests/bad-and-empty.srp): Distinguishes policy error, no data, and a consumed but unresolved observation.

## Extend the project

1. Compare an empty stream with a completely failed one using both status and count.

2. Preserve the original decision but report how many unconsumed records remain for a new secondary review.

## Reading the files

- [`src/domain.srp`](src/domain.srp) owns decisions and their documented return values.
- [`src/main.srp`](src/main.srp) feeds fixed data to the domain and prints the report.
- [`scarp.project`](scarp.project) describes the application entry and has no dependencies.

## Debugging checklist

- Verify the installed compiler before treating a syntax difference as an exercise failure.
- If a boundary test fails, check the state change and the returned value separately.
