# Dispatch cutoff and weekend rules

[हिन्दी](README.hi.md) · [Applied Labs](../README.md)

## Problem

Convert a weekday and minute into a small, deterministic dispatch schedule without pretending to implement a calendar.

The cutoff is 900 (15:00). Compare Friday one minute before the cutoff, exactly at it, and a weekend signup.

## Run the project

Use Scarp **v0.0.8-alpha.6** and run these commands from this directory. No package download, account, or live service is used.

```text
scarp verify .
scarp run .
scarp test --require-tests .
```

Compare the printed lines with [the expected output](expected.stdout). A successful type check alone does not prove the rules.

## Rules to preserve

- Weekdays are 0 Monday through 6 Sunday. Minutes range from 0 through 1439.
- The cutoff is excluded from same-day dispatch, even when the input minute exactly equals it.
- Weekend orders go to Monday. Friday after cutoff also goes to Monday.
- Invalid fields return an explicit invalid indicator rather than another weekday.

## Walk through the sample

1. Friday at 899 is still before cutoff and dispatches Friday.

2. Friday at minute 900 is at cutoff and dispatches Monday.

3. Saturday with a valid minute dispatches Monday, even before the same daily minute cutoff.

## Test the boundaries

- [cutoff](tests/cutoff.srp): Cutoff equality and both extreme cutoffs follow the same rule.

- [invalid](tests/invalid.srp): The invalid indicator cannot masquerade as Monday.

## Extend the project

1. Test a cutoff of zero to see that it disallows all same-day dispatch.

2. Test cutoff 1440 and a Friday order at 1439.

3. Design—but do not imply you already handle—a holiday exception fed by an explicit published calendar.

## Reading the files

- [`src/domain.srp`](src/domain.srp) owns decisions and their documented return values.
- [`src/main.srp`](src/main.srp) feeds fixed data to the domain and prints the report.
- [`scarp.project`](scarp.project) describes the application entry and has no dependencies.

## Debugging checklist

- Verify the installed compiler before treating a syntax difference as an exercise failure.
- If a boundary test fails, check the state change and the returned value separately.
