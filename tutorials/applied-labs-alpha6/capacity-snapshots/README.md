# Allocate two resources atomically

[हिन्दी](README.hi.md) · [Applied Labs](../README.md)

## Problem

A fictional art-room request needs whiteboard space and supply kits. Apply both changes together or preserve the exact prior snapshot.

Checking the first resource and writing it before checking the second causes a hidden partial reservation. Compare the values returned from both sides.

## Run the project

Use Scarp **v0.0.8-alpha.6** and run these commands from this directory. No package download, account, or live service is used.

```text
scarp verify .
scarp run .
scarp test --require-tests .
```

Compare the printed lines with [the expected output](expected.stdout). A successful type check alone does not prove the rules.

## Rules to preserve

- Check a fixed nonnegative capacity range up to 1000 for each resource before subtraction.
- Reject empty, negative or unavailable requests as separate reasons. An empty request is not a progress event.
- After rejection, return the supplied prior snapshot without normalizing it into an apparently valid state.

## Walk through the sample

1. A request for 2 whiteboard units and 8 kits is declined when only 5 kits remain, so all 6 board units stay available.

2. A second request for 2 board units and 5 kits is valid and commits both changes.

## Test the boundaries

- [pair-atomicity](tests/pair-atomicity.srp): Proves no partial debit on the unavailable resource.

- [invalid-priority](tests/invalid-priority.srp): Error classification does not turn an invalid snapshot into an empty valid one.

## Extend the project

1. Add an explicit two-step reservation report for successful batches that includes the exact failure index when a second request is rejected.

2. Design a separate release API and explain which original capacity ceiling you would need.

## Reading the files

- [`src/domain.srp`](src/domain.srp) owns decisions and their documented return values.
- [`src/main.srp`](src/main.srp) feeds fixed data to the domain and prints the report.
- [`scarp.project`](scarp.project) describes the application entry and has no dependencies.

## Debugging checklist

- Verify the installed compiler before treating a syntax difference as an exercise failure.
- If a boundary test fails, check the state change and the returned value separately.
