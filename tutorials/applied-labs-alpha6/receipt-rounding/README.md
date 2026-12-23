# Receipt rounding and reconciliation

[हिन्दी](README.hi.md) · [Applied Labs](../README.md)

## Problem

Build a tiny receipt calculator that distinguishes invoice-level rounding from per-line rounding. Both are legitimate conventions but the same receipt cannot mix them.

Three allocations each cost 0.015. The example deliberately prints both possible bills and the discrepancy so the operator can see the impact before selecting the posted total.

## Run the project

Use Scarp **v0.0.8-alpha.6** and run these commands from this directory. No package download, account, or live service is used.

```text
scarp verify .
scarp run .
scarp test --require-tests .
```

Compare the printed lines with [the expected output](expected.stdout). A successful type check alone does not prove the rules.

## Rules to preserve

- Use Decimal for source prices, multiplication and addition; never route monetary amounts through Float.
- Use half-even at two decimal places. A policy can change only if formatting, reconciliation and all matching tests change together.
- Difference means line-rounded total minus invoice-rounded total, and may be negative.
- A refund is modeled as signed amount, not as a second rounding mode.

## Walk through the sample

1. Each 0.015 rounds to 0.02 because 2 is the nearest even last digit at a tie.

2. Adding first gives 0.045; half-even at the receipt level gives 0.04, not 0.05.

3. Compare 0.06 and 0.04 before deciding which number the accounting policy actually posts.

## Test the boundaries

- [positive-and-zero](tests/positive-and-zero.srp): Separates discrepancy, display width, and arithmetic.

- [negative-and-low](tests/negative-and-low.srp): Checks symmetric refunds, negative differences, and zero display.

## Extend the project

1. Add an invoice where per-line rounding produces a smaller total. Predict the discrepancy sign before running it.

2. Add a reversing receipt and prove the reconciliation difference cancels.

3. Explain why formatting is a boundary operation and not an arithmetic input.

## Reading the files

- [`src/domain.srp`](src/domain.srp) owns decisions and their documented return values.
- [`src/main.srp`](src/main.srp) feeds fixed data to the domain and prints the report.
- [`scarp.project`](scarp.project) describes the application entry and has no dependencies.

## Debugging checklist

- Verify the installed compiler before treating a syntax difference as an exercise failure.
- If a boundary test fails, check the state change and the returned value separately.
