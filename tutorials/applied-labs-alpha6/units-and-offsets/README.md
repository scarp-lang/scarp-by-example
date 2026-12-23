# Convert temperatures with exact units and offsets

[हिन्दी](README.hi.md) · [Applied Labs](../README.md)

## Problem

Model Celsius and Kelvin as a named affine conversion. Keep absolute readings distinct from differences and reject values below absolute zero.

A direction tells whether to add or subtract 273.15. A temperature difference needs no offset because the offset cancels between endpoints.

## Run the project

Use Scarp **v0.0.8-alpha.6** and run these commands from this directory. No package download, account, or live service is used.

```text
scarp verify .
scarp run .
scarp test --require-tests .
```

Compare the printed lines with [the expected output](expected.stdout). A successful type check alone does not prove the rules.

## Rules to preserve

- Use exact Decimal with separate functions for each conversion direction.
- Both directions use the physical lower limit. Valid zero and refusal require separate status.
- A difference can be negative, but its endpoints must be valid absolute readings.

## Walk through the sample

1. 0 Celsius converts to 273.15 Kelvin and reverses exactly.

2. From 5 Celsius to −1 Celsius is −6 Kelvin of change, not a negative absolute Kelvin temperature.

## Test the boundaries

- [roundtrip](tests/roundtrip.srp): Verifies the Decimal conversion and absolute-zero boundary.

- [difference-and-bound](tests/difference-and-bound.srp): Valid negative changes are allowed, negative absolute endpoints are not.

## Extend the project

1. Classify values exactly at the lower bound and one hundredth of a degree below.

2. Write a round-trip test using a long decimal fraction, without formatting the intermediate value.

## Reading the files

- [`src/domain.srp`](src/domain.srp) owns decisions and their documented return values.
- [`src/main.srp`](src/main.srp) feeds fixed data to the domain and prints the report.
- [`scarp.project`](scarp.project) describes the application entry and has no dependencies.

## Debugging checklist

- Verify the installed compiler before treating a syntax difference as an exercise failure.
- If a boundary test fails, check the state change and the returned value separately.
