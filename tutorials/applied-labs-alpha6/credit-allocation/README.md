# Allocate indivisible credits

[हिन्दी](README.hi.md) · [Applied Labs](../README.md)

## Problem

Divide a fictional integer reward among three ordered recipients without losing units to rounding.

Split totals 20, 21 and 22. Assign each remaining unit to the next recipient in a known order.

## Run the project

Use Scarp **v0.0.8-alpha.6** and run these commands from this directory. No package download, account, or live service is used.

```text
scarp verify .
scarp run .
scarp test --require-tests .
```

Compare the printed lines with [the expected output](expected.stdout). A successful type check alone does not prove the rules.

## Rules to preserve

- Reject a negative total without creating negative allocations.
- The shares sum to the input total and differ by at most one.
- The first and second allocations receive the successive spare units; rounding is explicit.
- Zero is a valid allocation rather than a failure sentinel.

## Walk through the sample

1. 20 yields base 6 and remainder 2, so the first two receive 7 and the last receives 6.

2. 21 divides evenly into 7, 7, and 7.

3. 22 has one spare unit, assigned to the first slot only.

## Test the boundaries

- [conservation](tests/conservation.srp): A complete finite range checks conservation and spread after every allocation.

- [priority](tests/priority.srp): At the tiny boundary the priority matters most; rejected negative input stays separate.

[Rotation check](tests/rotation-oracle.srp) models 201 small allocations one credit at a time. The reference avoids division and remainder, so sharing the same arithmetic typo with the production allocator is less likely. Compare all three ordered positions; testing the sum alone would miss a misplaced remainder.

## Extend the project

1. Split one and two credits to make the spare-unit rule visible at tiny inputs.

2. Report the maximum spread between the three shares and assert that it is zero or one.

3. Design a rotating priority rule and specify the deterministic inputs it would need.

## Reading the files

- [`src/domain.srp`](src/domain.srp) owns decisions and their documented return values.
- [`src/main.srp`](src/main.srp) feeds fixed data to the domain and prints the report.
- [`scarp.project`](scarp.project) describes the application entry and has no dependencies.

## Debugging checklist

- Verify the installed compiler before treating a syntax difference as an exercise failure.
- If a boundary test fails, check the state change and the returned value separately.
