# Calculate usage across a meter rollover

[हिन्दी](README.hi.md) · [Applied Labs](../README.md)

## Problem

Compute usage from two inspected readings on a fixed-width meter. A backwards reading is a candidate for single rollover, not automatically valid usage.

Separate metering arithmetic from an operator-defined consumption ceiling. The two readings cannot prove how many revolutions happened.

## Run the project

Use Scarp **v0.0.8-alpha.6** and run these commands from this directory. No package download, account, or live service is used.

```text
scarp verify .
scarp run .
scarp test --require-tests .
```

Compare the printed lines with [the expected output](expected.stdout). A successful type check alone does not prove the rules.

## Rules to preserve

- Readings must be in 0 to period−1 and the configured cap must be smaller than the period.
- Compute the least nonnegative forward distance and reject it if it exceeds the configured cap.
- Return explicit uncertainty for rejected values; same reading admits zero under the one-interval cap assumption only.

## Walk through the sample

1. The forward path from 998 to 4 on a 1,000-position meter has six clicks.

2. From 600 to 5 takes 405 forward clicks and exceeds the stated 20-click limit.

## Test the boundaries

- [forward-window](tests/forward-window.srp): Checks inclusive cap and the ordinary non-rolling forward path.

- [config-and-reading](tests/config-and-reading.srp): Does not let modulo imply arbitrary invalid readings are valid.

## Extend the project

1. Use an exact-cap reading and then change one click to prove the limit is inclusive.

2. Explain why even valid readings cannot identify a reset, unrecorded rollover or replacement without an additional observation.

## Reading the files

- [`src/domain.srp`](src/domain.srp) owns decisions and their documented return values.
- [`src/main.srp`](src/main.srp) feeds fixed data to the domain and prints the report.
- [`scarp.project`](scarp.project) describes the application entry and has no dependencies.

## Debugging checklist

- Verify the installed compiler before treating a syntax difference as an exercise failure.
- If a boundary test fails, check the state change and the returned value separately.
