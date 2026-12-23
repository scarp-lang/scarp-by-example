# Reject an edit against an old ledger version

[हिन्दी](README.hi.md) · [Applied Labs](../README.md)

## Problem

Use a monotonically increasing revision to make local project updates conditional. A client that read an old snapshot must not erase a later valid change.

This is a value-level precondition exercise. It is not a database, an authentication mechanism, or proof of behavior under concurrency.

## Run the project

Use Scarp **v0.0.8-alpha.6** and run these commands from this directory. No package download, account, or live service is used.

```text
scarp verify .
scarp run .
scarp test --require-tests .
```

Compare the printed lines with [the expected output](expected.stdout). A successful type check alone does not prove the rules.

## Rules to preserve

- Revisions must be between zero and one million. Refuse further changes at exhaustion.
- Check the expected revision first. Valid changes must affect an existing key and hold resulting balance in 0 through 100.
- Reject zero delta rather than incrementing a version without a change. Every successful edit increments exactly once.

## Walk through the sample

1. Revision 3 with a balance of 10 accepts −2 and returns revision 4 with a balance of 8.

2. A second edit still expecting 3 is refused even if the value would be within bounds.

## Test the boundaries

- [one-advance](tests/one-advance.srp): A successful edit affects just one record and advances once.

- [priority-and-exhaustion](tests/priority-and-exhaustion.srp): Reports stale views and exhausted revisions before attempting a mutation.

## Extend the project

1. Add a no-op distinction instead of rejection and keep the revision monotonic only for stored changes.

2. Demonstrate what extra operation a real concurrent store would need to ensure the comparison and commit are atomic.

## Reading the files

- [`src/domain.srp`](src/domain.srp) owns decisions and their documented return values.
- [`src/main.srp`](src/main.srp) feeds fixed data to the domain and prints the report.
- [`scarp.project`](scarp.project) describes the application entry and has no dependencies.

## Debugging checklist

- Verify the installed compiler before treating a syntax difference as an exercise failure.
- If a boundary test fails, check the state change and the returned value separately.
