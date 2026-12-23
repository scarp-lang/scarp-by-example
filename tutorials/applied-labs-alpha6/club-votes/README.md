# Count a small club ballot with explicit abstentions

[हिन्दी](README.hi.md) · [Applied Labs](../README.md)

## Problem

Count two local options and explicit abstention without treating a blank or unexpected value as a vote. Report a tie without inventing a winner.

Use a fictional meeting, not real voter data. Separate accepted abstention from malformed input and distinguish a valid winner from a meeting without any decisive votes.

## Run the project

Use Scarp **v0.0.8-alpha.6** and run these commands from this directory. No package download, account, or live service is used.

```text
scarp verify .
scarp run .
scarp test --require-tests .
```

Compare the printed lines with [the expected output](expected.stdout). A successful type check alone does not prove the rules.

## Rules to preserve

- Normalize surrounding whitespace only; accepted labels are A, B and Abstain exactly.
- If nobody chooses either option, report no decision even if all attendees explicitly abstain.
- Each incoming value is counted in exactly one bucket.

## Walk through the sample

1. A with spaces and literal A both count toward A. An unexpected lower-case a does not.

2. The sample has a winner, one explicit abstention and one rejected ballot.

## Test the boundaries

- [buckets](tests/buckets.srp): Asserts one bucket per value including two malformed blanks.

- [abstention](tests/abstention.srp): Explicit abstention is neither malformed input nor a competing option.

## Extend the project

1. Make an explicit alternate normalization policy and test which labels become invalid or admitted.

2. Add a valid tie with the same rejected count as a no-decision fixture, and explain why outcomes differ.

## Reading the files

- [`src/domain.srp`](src/domain.srp) owns decisions and their documented return values.
- [`src/main.srp`](src/main.srp) feeds fixed data to the domain and prints the report.
- [`scarp.project`](scarp.project) describes the application entry and has no dependencies.

## Debugging checklist

- Verify the installed compiler before treating a syntax difference as an exercise failure.
- If a boundary test fails, check the state change and the returned value separately.
