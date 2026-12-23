# Calculate progressive work credits across tiers

[हिन्दी](README.hi.md) · [Applied Labs](../README.md)

## Problem

Apply three fictional credit rates to quantities from their own bands. A threshold affects only the units in the next band, not all preceding work.

The first three units earn 5 credits each, the next four earn 8 each, and additional units earn 11 each. This is not a compensation, wage or tax calculator.

## Run the project

Use Scarp **v0.0.8-alpha.6** and run these commands from this directory. No package download, account, or live service is used.

```text
scarp verify .
scarp run .
scarp test --require-tests .
```

Compare the printed lines with [the expected output](expected.stdout). A successful type check alone does not prove the rules.

## Rules to preserve

- Admit only counts from 0 through 1,000,000. Rejection must not produce a plausible credited total.
- No earlier band changes when a later threshold is crossed.
- Return the counts in all three bands plus the final credit total for auditability.

## Walk through the sample

1. Seven units earns 3 × 5 plus 4 × 8: 47, with no top-band units.

2. Eight units adds one at rate 11, yielding 58 without rerating the earlier seven units.

## Test the boundaries

- [increment-oracle](tests/increment-oracle.srp): Builds the expected total one unit at a time rather than repeating the production split.

- [whole-policy](tests/whole-policy.srp): The inclusive cap remains valid and the first value outside it is refused.

## Extend the project

1. Track the difference between totals at n and n+1, and prove it equals that added unit’s own rate.

2. Allow the rates to be configurable without allowing invalid or reversed bounds. Add an explicit result for a malformed policy.

## Reading the files

- [`src/domain.srp`](src/domain.srp) owns decisions and their documented return values.
- [`src/main.srp`](src/main.srp) feeds fixed data to the domain and prints the report.
- [`scarp.project`](scarp.project) describes the application entry and has no dependencies.

## Debugging checklist

- Verify the installed compiler before treating a syntax difference as an exercise failure.
- If a boundary test fails, check the state change and the returned value separately.
