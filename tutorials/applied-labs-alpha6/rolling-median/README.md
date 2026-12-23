# Smooth isolated spikes with a rolling median

[हिन्दी](README.hi.md) · [Applied Labs](../README.md)

## Problem

Produce a filtered series using the median of each overlapping three-value window. Preserve the input and do not invent missing neighbors at its endpoints.

This is a deterministic demonstration for fictional equipment readings, not evidence about a particular sensor or a license to discard measurements. Use the output as a derived view.

## Run the project

Use Scarp **v0.0.8-alpha.6** and run these commands from this directory. No package download, account, or live service is used.

```text
scarp verify .
scarp run .
scarp test --require-tests .
```

Compare the printed lines with [the expected output](expected.stdout). A successful type check alone does not prove the rules.

## Rules to preserve

- For every interior index, compare three values and choose the middle one. This definition handles duplicates without averaging.
- Copy endpoints unchanged. An input with fewer than three samples is returned as-is.
- Refuse series longer than 100 samples as a separate result. Each emitted value must correspond to the original index.
- Always read from the original series. Do not let one filtered value change the neighborhood of the next.

## Walk through the sample

1. The 100 in [8, 9, 100, 10, 11] becomes 10. The input peak is still present in the original series.

2. The value at index three becomes 11 because its original neighbors are 100 and 11, not the just-computed 10.

3. The output has the same length and retains both endpoints exactly.

## Test the boundaries

- [source-neighborhood](tests/source-neighborhood.srp): Catches chained updates and simultaneous changes to the source.

- [short-and-equal](tests/short-and-equal.srp): Handles repeated readings, unchanged short lists, and bounded input refusal.

## Extend the project

1. Choose two consecutive spikes and explain why one median filter may not remove them both.

2. Add an adversarial case where using previously smoothed samples changes the output. Keep the source immutable.

## Reading the files

- [`src/domain.srp`](src/domain.srp) owns decisions and their documented return values.
- [`src/main.srp`](src/main.srp) feeds fixed data to the domain and prints the report.
- [`scarp.project`](scarp.project) describes the application entry and has no dependencies.

## Debugging checklist

- Verify the installed compiler before treating a syntax difference as an exercise failure.
- If a boundary test fails, check the state change and the returned value separately.
