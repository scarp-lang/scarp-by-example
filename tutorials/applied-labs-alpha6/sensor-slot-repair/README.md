# Repair a fixed array without overwriting history

[हिन्दी](README.hi.md) · [Applied Labs](../README.md)

## Problem

Repair a missing slot in a four-sensor calibration record only when both immediate neighbors are available. Keep the original snapshot for comparison.

Use integer unit readings, where −1 explicitly means missing. Do not let the reconstruction pretend that an estimate is measured.

## Run the project

Use Scarp **v0.0.8-alpha.6** and run these commands from this directory. No package download, account, or live service is used.

```text
scarp verify .
scarp run .
scarp test --require-tests .
```

Compare the printed lines with [the expected output](expected.stdout). A successful type check alone does not prove the rules.

## Rules to preserve

- Only interior positions are repairable by this rule; an endpoint is not a two-neighbor estimate.
- Keep the input immutable, and never override a value that is already present.
- Require neighbors from 0 through 10,000, round the midpoint down, and return a status alongside the edited array.

## Walk through the sample

1. The four recorded values are 15, missing, 30, 33. The first interior gap can be repaired to 22 while preserving −1 in the original.

2. The next attempt selects a present slot and is rejected without changing the last proven snapshot.

## Test the boundaries

- [preservation](tests/preservation.srp): Checks every slot and the original snapshot.

- [refusal](tests/refusal.srp): No lookup beyond the array, and no cascading guessed repair.

## Extend the project

1. Use two gaps in a row and prove that an absent neighbor blocks the edit.

2. Create a new explicit output column for measured versus estimated values. Why cannot a caller infer that distinction from the integer alone?

## Reading the files

- [`src/domain.srp`](src/domain.srp) owns decisions and their documented return values.
- [`src/main.srp`](src/main.srp) feeds fixed data to the domain and prints the report.
- [`scarp.project`](scarp.project) describes the application entry and has no dependencies.

## Debugging checklist

- Verify the installed compiler before treating a syntax difference as an exercise failure.
- If a boundary test fails, check the state change and the returned value separately.
