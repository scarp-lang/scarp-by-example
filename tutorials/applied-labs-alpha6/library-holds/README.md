# Replay a library hold queue from immutable events

[हिन्दी](README.hi.md) · [Applied Labs](../README.md)

## Problem

Build a miniature hold ledger. Replay place, cancel, and hand-off events into a live queue instead of editing completed history.

The first request has priority. Canceling one card does not move any other cards. A wrong hand-off is refused rather than handing a reserved item to a later request.

## Run the project

Use Scarp **v0.0.8-alpha.6** and run these commands from this directory. No package download, account, or live service is used.

```text
scarp verify .
scarp run .
scarp test --require-tests .
```

Compare the printed lines with [the expected output](expected.stdout). A successful type check alone does not prove the rules.

## Rules to preserve

- Only positive card identifiers are valid; an active card may appear only once.
- An absent card cannot be canceled. A hand-off can only remove the queue front.
- An invalid action has the same queue before and after, plus a distinguishable status.
- Replay counts refusals; it cannot promote a rejected hand-off into an accepted event.

## Walk through the sample

1. Place 17, then 42. A hand-off for 42 while 17 is active is refused.

2. Cancel 17. 42 is now first and a genuine hand-off empties the queue.

3. The replay report distinguishes the final empty queue from a failed hand-off.

## Test the boundaries

- [priority](tests/priority.srp): Rejects a late card without changing either old snapshot.

- [replay-conservation](tests/replay-conservation.srp): Every operation is counted once, and the surviving card has the correct priority.

## Extend the project

1. Write a comparison proving that swapping cancellation and the wrong hand-off changes the outcome.

2. Add an explicit no-op status for canceling a missing card and decide whether it should increment refusal counts.

3. Test every prefix twice to prove that replay does not mutate the input journal.

## Reading the files

- [`src/domain.srp`](src/domain.srp) owns decisions and their documented return values.
- [`src/main.srp`](src/main.srp) feeds fixed data to the domain and prints the report.
- [`scarp.project`](scarp.project) describes the application entry and has no dependencies.

## Debugging checklist

- Verify the installed compiler before treating a syntax difference as an exercise failure.
- If a boundary test fails, check the state change and the returned value separately.
