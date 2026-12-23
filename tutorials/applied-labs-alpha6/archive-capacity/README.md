# Packing a large archive without overflow

[हिन्दी](README.hi.md) · [Applied Labs](../README.md)

## Problem

Plan fixed-size archive packs using BigInt. Check both zero and exact division without narrowing the source size to a machine integer.

A collection may span more than a machine integer can represent. Quotient and remainder can still tell you whether another pack is needed.

## Run the project

Use Scarp **v0.0.8-alpha.6** and run these commands from this directory. No package download, account, or live service is used.

```text
scarp verify .
scarp run .
scarp test --require-tests .
```

Compare the printed lines with [the expected output](expected.stdout). A successful type check alone does not prove the rules.

## Rules to preserve

- Reject negative archive size and nonpositive pack size before dividing.
- Allocate a last partial pack only when the remainder is positive; no empty trailing packs.
- Use a separate Boolean status; a successful empty archive and a rejected request both have zero counts.

## Walk through the sample

1. Dividing 1000000000000000000003 bytes by 1000 gives an exact floor of 1000000000000000000 and remainder 3.

2. Only the remainder contributes one extra pack; do not add one to an exact division.

## Test the boundaries

- [rounding-and-exact](tests/rounding-and-exact.srp): Tests both sides of a pack boundary above signed 64-bit range.

- [rejected-and-empty](tests/rejected-and-empty.srp): Covers empty success, negative source and zero divisor separately.

## Extend the project

1. Verify that count times capacity is at least the size and that removing any pack would leave too little capacity for nonempty archives.

2. Add a huge exact-division case and ensure no empty extra pack appears.

## Reading the files

- [`src/domain.srp`](src/domain.srp) owns decisions and their documented return values.
- [`src/main.srp`](src/main.srp) feeds fixed data to the domain and prints the report.
- [`scarp.project`](scarp.project) describes the application entry and has no dependencies.

## Debugging checklist

- Verify the installed compiler before treating a syntax difference as an exercise failure.
- If a boundary test fails, check the state change and the returned value separately.
