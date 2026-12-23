# Shift coverage as persistent snapshots

[हिन्दी](README.hi.md) · [Applied Labs](../README.md)

## Problem

Use an immutable map to plan staffing and compare the proposed roster with the published one. Rejected or no-op edits must leave the exact original state available for review.

The Monday shift starts at two people. A trial increase to three cannot change the original map, and closing a shift is not the same as assigning zero people to a known shift.

## Run the project

Use Scarp **v0.0.8-alpha.6** and run these commands from this directory. No package download, account, or live service is used.

```text
scarp verify .
scarp run .
scarp test --require-tests .
```

Compare the printed lines with [the expected output](expected.stdout). A successful type check alone does not prove the rules.

## Rules to preserve

- A known open slot may have zero staff. An absent slot cannot have staff adjusted until a slot is explicitly created.
- Current staff and proposed staff stay between zero and 24. Delta is checked before arithmetic so extreme non-domain inputs cannot overflow.
- Only a known slot at zero may be closed. A closure returns a new map; comparisons should retain the base roster.

## Walk through the sample

1. Print the original and proposed Monday counts side by side. The original still prints 2.

2. An attempted close on Monday is rejected. The Tuesday zero slot can be closed.

3. Tuesday remains present in the original even after the proposal omits it.

## Test the boundaries

- [admission](tests/admission.srp): Checks upper bound, excessive deltas and absent slots.

- [closure](tests/closure.srp): Separates a zero-staff slot, a missing slot and an unchanged old snapshot.

## Extend the project

1. Try 24 as an admitted result and 25 as a rejected result, then compare complete maps.

2. Create a dry-run operation that stages two changes but preserves the first map if either fails.

3. Explain the consequences of using zero as the lookup default without an explicit presence check.

## Reading the files

- [`src/domain.srp`](src/domain.srp) owns decisions and their documented return values.
- [`src/main.srp`](src/main.srp) feeds fixed data to the domain and prints the report.
- [`scarp.project`](scarp.project) describes the application entry and has no dependencies.

## Debugging checklist

- Verify the installed compiler before treating a syntax difference as an exercise failure.
- If a boundary test fails, check the state change and the returned value separately.
