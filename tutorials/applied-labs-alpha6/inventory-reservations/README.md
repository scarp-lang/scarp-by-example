# Inventory reservations

[हिन्दी](README.hi.md) · [Applied Labs](../README.md)

## Problem

Separate stock on hand from stock already reserved. Reject an oversized reservation without modifying either value.

A shop starts with 18 objects, of which 6 are reserved. Reserve 7, attempt to reserve another 8, then release 4.

## Run the project

Use Scarp **v0.0.8-alpha.6** and run these commands from this directory. No package download, account, or live service is used.

```text
scarp verify .
scarp run .
scarp test --require-tests .
```

Compare the printed lines with [the expected output](expected.stdout). A successful type check alone does not prove the rules.

## Rules to preserve

- A valid state satisfies 0 ≤ reserved ≤ on hand. An invalid initial state is never repaired by accident.
- A reservation equal to the available balance succeeds; an extra unit does not.
- Releasing reservations cannot invent stock or release more units than reserved.
- Return a Boolean outcome separately instead of treating a repeated balance as a success.

## Walk through the sample

1. The initial availability is 18 − 6 = 12.

2. Reserving 7 raises held to 13 and leaves 5 available. A request for 8 now fails.

3. Releasing 4 leaves 9 reserved and 9 available; on-hand stock is still 18.

## Test the boundaries

- [limits](tests/limits.srp): An exact-capacity booking does not cross capacity, and an invalid starting state is visible.

- [atomicity](tests/atomicity.srp): Both rejected transitions preserve the old hold; releasing exactly the hold reaches zero.

[Reversibility check](tests/reversibility.srp) loops over 2,925 small stock, prior-hold, and request combinations. It predicts admission without calling the production validator. When a hold is accepted, restoring it must give exactly the original state; when it is refused, no restoration should be needed.

## Extend the project

1. After release, try reserving exactly the remaining 9. Check the available balance becomes zero.

2. Add a failed release immediately after the successful one and check that it returns the same held count.

3. Design a receipt operation that raises stock and never changes reserved. Establish its zero and negative behavior first.

## Reading the files

- [`src/domain.srp`](src/domain.srp) owns decisions and their documented return values.
- [`src/main.srp`](src/main.srp) feeds fixed data to the domain and prints the report.
- [`scarp.project`](scarp.project) describes the application entry and has no dependencies.

## Debugging checklist

- Verify the installed compiler before treating a syntax difference as an exercise failure.
- If a boundary test fails, check the state change and the returned value separately.
