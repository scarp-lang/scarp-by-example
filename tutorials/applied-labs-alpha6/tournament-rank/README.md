# Explain an exact three-stage tournament ranking

[हिन्दी](README.hi.md) · [Applied Labs](../README.md)

## Problem

Rank eligible teams by points, total goal difference, then goals scored, and report the first rule that separates them. A complete tie stays a tie.

Two records with the same points can rank differently. The report preserves why and never assigns a random or alphabetical winner to an identical sporting record.

## Run the project

Use Scarp **v0.0.8-alpha.6** and run these commands from this directory. No package download, account, or live service is used.

```text
scarp verify .
scarp run .
scarp test --require-tests .
```

Compare the printed lines with [the expected output](expected.stdout). A successful type check alone does not prove the rules.

## Rules to preserve

- Use the first difference only: a lower-priority number must not overturn a higher-priority decision.
- Reject invalid negative or oversized input counts before subtracting scored and conceded.
- Return a neutral tie for perfectly equal records. Do not invent head-to-head data.

## Walk through the sample

1. Blue and Green each have 9 points and +3 goal difference. Green scored 7 while Blue scored 6, so the third rule applies.

2. Red has 10 points and wins the relation even though its goal difference is worse.

## Test the boundaries

- [precedence](tests/precedence.srp): Higher-priority wins cannot be overwritten by better low-priority numbers.

- [tie-and-reversal](tests/tie-and-reversal.srp): Tie and invalid share neutral rank but differ in reported reason.

## Extend the project

1. Reverse the two arguments and show that the reason stays equal while the side of the winner reverses.

2. Add a presentation-only alphabetical display for unresolved ties without turning it into a sporting rule.

## Reading the files

- [`src/domain.srp`](src/domain.srp) owns decisions and their documented return values.
- [`src/main.srp`](src/main.srp) feeds fixed data to the domain and prints the report.
- [`scarp.project`](scarp.project) describes the application entry and has no dependencies.

## Debugging checklist

- Verify the installed compiler before treating a syntax difference as an exercise failure.
- If a boundary test fails, check the state change and the returned value separately.
