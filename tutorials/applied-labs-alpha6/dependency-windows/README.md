# Schedule an acyclic chain and parallel sibling work

[हिन्दी](README.hi.md) · [Applied Labs](../README.md)

## Problem

Compute the earliest finish for a tiny fictional project with validated backward dependency indices. Parallel prerequisites finish at their maximum, not their sum.

The published input contract supplies tasks in dependency order and does not attempt to repair cyclic graphs. A negative-one dependency marks no prerequisite and is handled before indexing.

## Run the project

Use Scarp **v0.0.8-alpha.6** and run these commands from this directory. No package download, account, or live service is used.

```text
scarp verify .
scarp run .
scarp test --require-tests .
```

Compare the printed lines with [the expected output](expected.stdout). A successful type check alone does not prove the rules.

## Rules to preserve

- Each task has a duration and two prerequisite indices. Real indices must precede the current task.
- Reject an invalid task before reading its referenced index or returning any partial schedule.
- Bound the project at twelve tasks and the duration at 1,440 units per task.
- The latest finish among all branches measures project length, not necessarily the last listed task.

## Walk through the sample

1. An eight-unit and a five-unit sibling both start at zero. Their dependent four-unit task finishes at twelve.

2. An independent task listed afterward finishes after one unit, but the project still needs twelve.

## Test the boundaries

- [parallel-clock](tests/parallel-clock.srp): Checks sibling overlap and an unrelated task after the critical branch.

- [published-order](tests/published-order.srp): Refuses self references, illegal negative sentinel and oversize duration before publication.

## Extend the project

1. Add validation for labels next to each task without letting a label replace its stable dependency index.

2. Explain why an invalid edge rejected by this input contract is not in itself evidence of a cycle.

## Reading the files

- [`src/domain.srp`](src/domain.srp) owns decisions and their documented return values.
- [`src/main.srp`](src/main.srp) feeds fixed data to the domain and prints the report.
- [`scarp.project`](scarp.project) describes the application entry and has no dependencies.

## Debugging checklist

- Verify the installed compiler before treating a syntax difference as an exercise failure.
- If a boundary test fails, check the state change and the returned value separately.
