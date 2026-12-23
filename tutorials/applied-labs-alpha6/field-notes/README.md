# Flatten field observations without averaging away an empty site

[हिन्दी](README.hi.md) · [Applied Labs](../README.md)

## Problem

Read a bounded nested list of measurements, aggregate valid values by contributing observation and report the empty or rejected groups independently.

An average of site averages gives tiny and busy sites equal weight. This application intentionally uses the number of usable observations, preserves exclusions, and reports the remainder of integer division instead of hiding it.

## Run the project

Use Scarp **v0.0.8-alpha.6** and run these commands from this directory. No package download, account, or live service is used.

```text
scarp verify .
scarp run .
scarp test --require-tests .
```

Compare the printed lines with [the expected output](expected.stdout). A successful type check alone does not prove the rules.

## Rules to preserve

- Treat readings from 0 through 100 as valid. Zero is data, never a missing marker.
- Do not aggregate more than 16 groups or more than 32 measurements per group. Refuse the whole request before aggregating oversized data.
- Separately count observed, rejected, and empty groups. An all-invalid group is empty of useful readings, not a numerical zero.
- With no valid readings, return a distinct unavailable state before division.

## Walk through the sample

1. The sites [9, 21], [90] and [−1, 120] contribute 120 total from three readings. The last site has no accepted value.

2. The correct observation mean is 40, not the equal-weight site mean (15 + 90) / 2.

3. The second sample has one measurement of zero. It is a successful observable zero with count one.

## Test the boundaries

- [weighted-and-remainder](tests/weighted-and-remainder.srp): Reconstructs the original total from quotient, count and remainder.

- [unavailable-and-cap](tests/unavailable-and-cap.srp): Rejects size excess before partial aggregation, and preserves missing evidence.

## Extend the project

1. Find an input where the remainder is nonzero, and explain how to format the exact fraction without changing the arithmetic.

2. Add an equal-site average as a separate named metric only; do not substitute it for the observation-weighted result.

## Reading the files

- [`src/domain.srp`](src/domain.srp) owns decisions and their documented return values.
- [`src/main.srp`](src/main.srp) feeds fixed data to the domain and prints the report.
- [`scarp.project`](scarp.project) describes the application entry and has no dependencies.

## Debugging checklist

- Verify the installed compiler before treating a syntax difference as an exercise failure.
- If a boundary test fails, check the state change and the returned value separately.
