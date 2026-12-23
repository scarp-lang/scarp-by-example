# Report survey coverage without integer truncation

[हिन्दी](README.hi.md) · [Applied Labs](../README.md)

## Problem

Classify the share of valid responses in a fictional survey using safe cross multiplication, not integer division. Keep zero eligible count explicitly unavailable.

Public examples often write responses / eligible and get zero when the number is fractional. Here the output includes the original numerator and denominator so it can be audited.

## Run the project

Use Scarp **v0.0.8-alpha.6** and run these commands from this directory. No package download, account, or live service is used.

```text
scarp verify .
scarp run .
scarp test --require-tests .
```

Compare the printed lines with [the expected output](expected.stdout). A successful type check alone does not prove the rules.

## Rules to preserve

- Counts must be nonnegative, responses cannot exceed eligible, and the maximum input is one million before multiplication.
- High means at least four fifths, medium means at least one half, and lower values are low.
- A zero denominator never counts as low coverage.

## Walk through the sample

1. Eight of ten is high exactly on the four-fifths boundary.

2. Four hundred ninety-nine of one thousand is below half even though rounding could display 50%.

## Test the boundaries

- [thresholds](tests/thresholds.srp): Tests inclusivity without using rounding.

- [missing-versus-error](tests/missing-versus-error.srp): Preserves the actual rejected counts for audit rather than silently clamping them.

## Extend the project

1. Add the first value just above one half for an odd sample size.

2. Show exact raw counts next to an optional formatted percentage so the bucket rule can be checked.

## Reading the files

- [`src/domain.srp`](src/domain.srp) owns decisions and their documented return values.
- [`src/main.srp`](src/main.srp) feeds fixed data to the domain and prints the report.
- [`scarp.project`](scarp.project) describes the application entry and has no dependencies.

## Debugging checklist

- Verify the installed compiler before treating a syntax difference as an exercise failure.
- If a boundary test fails, check the state change and the returned value separately.
