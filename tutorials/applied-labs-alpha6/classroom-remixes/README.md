# Merge exercise results without losing the originals

[हिन्दी](README.hi.md) · [Applied Labs](../README.md)

## Problem

Combine two independently tuned exercise result maps, but do not silently choose when two scores disagree. Return both the reconciled map and a conflict map.

You want to carry forward disjoint and exactly agreeing scores. The recorded score pair is useful to an instructor, but it is not a resolved score.

## Run the project

Use Scarp **v0.0.8-alpha.6** and run these commands from this directory. No package download, account, or live service is used.

```text
scarp verify .
scarp run .
scarp test --require-tests .
```

Compare the printed lines with [the expected output](expected.stdout). A successful type check alone does not prove the rules.

## Rules to preserve

- Admit input scores only in 0–100. Distinguish true zero from an absent key.
- When both maps contain a valid unequal pair, omit that key from reconciled results and preserve both sides in a stable left/right order.
- If either included score is invalid, record that key explicitly and do not admit either score.
- Retain both original maps unchanged. A map entry is a measurement, not an authorization for resolving its conflict.

## Walk through the sample

1. Both cards agree on triangle, but report 30 and 60 for circle. The merged output keeps triangle and records circle as a conflict.

2. Only the right card offers rectangle. It is accepted if valid even when the left map has a legitimate zero for another key.

## Test the boundaries

- [zero-and-conflict](tests/zero-and-conflict.srp): Two actual zeroes remain valid while unresolved conflicts stay out of the result.

- [invalid-and-symmetric](tests/invalid-and-symmetric.srp): A valid-looking score on one side cannot mask invalid source data on the other.

## Extend the project

1. Swap the source maps and check which outputs should stay equal, and which pairs should reverse.

2. Keep an explicit review decision in a third map rather than changing the source measurements.

## Reading the files

- [`src/domain.srp`](src/domain.srp) owns decisions and their documented return values.
- [`src/main.srp`](src/main.srp) feeds fixed data to the domain and prints the report.
- [`scarp.project`](scarp.project) describes the application entry and has no dependencies.

## Debugging checklist

- Verify the installed compiler before treating a syntax difference as an exercise failure.
- If a boundary test fails, check the state change and the returned value separately.
