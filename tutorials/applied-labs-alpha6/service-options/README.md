# Compare service plans without inventing a single score

[हिन्दी](README.hi.md) · [Applied Labs](../README.md)

## Problem

Compare fictional service options by two cost-like measures. Return every non-dominated candidate rather than burying a priority in a weighted total.

An option is worse only when a different, admitted option is no worse on both measures and strictly better on at least one. These measures are illustrative, not currency or a recommendation.

## Run the project

Use Scarp **v0.0.8-alpha.6** and run these commands from this directory. No package download, account, or live service is used.

```text
scarp verify .
scarp run .
scarp test --require-tests .
```

Compare the printed lines with [the expected output](expected.stdout). A successful type check alone does not prove the rules.

## Rules to preserve

- Accept integer measures only from zero through 100,000. Omit invalid options before comparison and count them separately.
- Keep equal options in input order, because none is strictly better than another. Caller may deduplicate separately if explicitly requested.
- Cap the list at 50 before quadratic comparison.
- Return original indices to preserve the option identity rather than relying on display labels.

## Walk through the sample

1. (4,9) and (8,5) are both kept: each wins one separate measure.

2. (9,9) is dropped because (4,9) is better on the first measure and equal on the second.

3. Another (4,9) remains as a separate option, and a negative measurement is counted as invalid.

## Test the boundaries

- [disagreement-and-tie](tests/disagreement-and-tie.srp): Duplicates preserve identity, while strictly worse options drop.

- [invalid-does-not-dominate](tests/invalid-does-not-dominate.srp): A physically invalid option cannot win merely by looking low.

## Extend the project

1. Find a dominated chain whose final option is dominated by more than one predecessor. Explain why finding any one is enough for removal.

2. Check that reversing input order reverses the presentation order of survivors but does not change the admitted values.

## Reading the files

- [`src/domain.srp`](src/domain.srp) owns decisions and their documented return values.
- [`src/main.srp`](src/main.srp) feeds fixed data to the domain and prints the report.
- [`scarp.project`](scarp.project) describes the application entry and has no dependencies.

## Debugging checklist

- Verify the installed compiler before treating a syntax difference as an exercise failure.
- If a boundary test fails, check the state change and the returned value separately.
