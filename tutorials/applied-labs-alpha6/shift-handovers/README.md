# Check a shift handover protocol

[हिन्दी](README.hi.md) · [Applied Labs](../README.md)

## Problem

Build an event state machine for passing a fictional equipment checklist between shifts. Keep failed transitions distinct from real sign-off.

A missing acknowledgment may not be invented from a later event. A blocked checklist can reopen only by explicitly fixing the recorded problem.

## Run the project

Use Scarp **v0.0.8-alpha.6** and run these commands from this directory. No package download, account, or live service is used.

```text
scarp verify .
scarp run .
scarp test --require-tests .
```

Compare the printed lines with [the expected output](expected.stdout). A successful type check alone does not prove the rules.

## Rules to preserve

- Start from draft, then review; a report can block only during review.
- A clear event can reopen only a blocked handover. Sign-off requires active review.
- Signed state is terminal. Rejected events are counted but do not mutate the workflow.

## Walk through the sample

1. Review, report, sign, clear, and sign demonstrates a rejected sign while blocked followed by the only legal path.

2. A final report after sign-off remains rejected and cannot reopen the finished record.

## Test the boundaries

- [terminal](tests/terminal.srp): The terminal transition cannot be undone by arbitrary events.

- [requires-review](tests/requires-review.srp): Wrong order cannot accidentally complete the sign-off.

## Extend the project

1. Add a revision action available during review and test it cannot reopen a signed record.

2. Design an audit entry explaining why a transition was rejected without modifying the recorded previous state.

## Reading the files

- [`src/domain.srp`](src/domain.srp) owns decisions and their documented return values.
- [`src/main.srp`](src/main.srp) feeds fixed data to the domain and prints the report.
- [`scarp.project`](scarp.project) describes the application entry and has no dependencies.

## Debugging checklist

- Verify the installed compiler before treating a syntax difference as an exercise failure.
- If a boundary test fails, check the state change and the returned value separately.
