# Room booking boundaries

[हिन्दी](README.hi.md) · [Applied Labs](../README.md)

## Problem

Represent a minute-of-day interval as closed at the start and open at the end. Treat an invalid interval differently from an overlap.

A room is reserved from minute 540 to 600 and from 660 to 720. Classify three proposed bookings.

## Run the project

Use Scarp **v0.0.8-alpha.6** and run these commands from this directory. No package download, account, or live service is used.

```text
scarp verify .
scarp run .
scarp test --require-tests .
```

Compare the printed lines with [the expected output](expected.stdout). A successful type check alone does not prove the rules.

## Rules to preserve

- Both endpoints belong to a daily minute coordinate system, not a time zone.
- A booking must have positive duration and end at or before 1440.
- Adjacency is not overlap: a morning interval ending at 600 cannot consume minute 600.
- An invalid existing reservation yields invalid schedule rather than a misleading available state.

## Walk through the sample

1. [600, 660) begins and ends exactly on the adjacent boundaries, so it is free.

2. [590, 610) crosses the end of the first reservation and is in conflict.

3. [720, 720) has zero duration, so invalid is reported before overlap checks.

## Test the boundaries

- [day-bounds](tests/day-bounds.srp): Check lower and upper day bounds without turning the stop value into an included minute.

- [overlap](tests/overlap.srp): Adjacent boundaries are permitted, and one overlapping minute is sufficient for rejection.

[Minute-by-minute check](tests/minute-oracle.srp) marks actual occupied minutes in a six-minute toy day and checks 1,764 pairs in both argument orders. The reference is intentionally inefficient and small; the production inequality remains constant time and covers full-day intervals.

## Extend the project

1. Test [0, 1) and [1439, 1440) without adding calendar rules.

2. Make the second reservation invalid and verify that even an otherwise free interval is rejected.

3. Extend the classifier to a bounded list of existing bookings; keep invalid-input and conflict results separate.

## Reading the files

- [`src/domain.srp`](src/domain.srp) owns decisions and their documented return values.
- [`src/main.srp`](src/main.srp) feeds fixed data to the domain and prints the report.
- [`scarp.project`](scarp.project) describes the application entry and has no dependencies.

## Debugging checklist

- Verify the installed compiler before treating a syntax difference as an exercise failure.
- If a boundary test fails, check the state change and the returned value separately.
