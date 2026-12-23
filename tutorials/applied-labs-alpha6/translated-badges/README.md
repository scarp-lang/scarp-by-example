# Translated captions and byte budgets

[हिन्दी](README.hi.md) · [Applied Labs](../README.md)

## Problem

Check a caption against separate character and UTF-8 byte limits for a fictional label printer. Explain precisely what this check does not measure.

A storage budget and an on-screen design target are not interchangeable. A code-point count is not a grapheme count or a display-cell width.

## Run the project

Use Scarp **v0.0.8-alpha.6** and run these commands from this directory. No package download, account, or live service is used.

```text
scarp verify .
scarp run .
scarp test --require-tests .
```

Compare the printed lines with [the expected output](expected.stdout). A successful type check alone does not prove the rules.

## Rules to preserve

- Trim outer whitespace, then count Unicode code points and UTF-8 bytes independently.
- A blank caption and a nonempty over-budget caption are independent rejection reasons. Preserve a stable priority for the reported reason.
- Never cut off byte fragments to force a fit. The caller decides how to rewrite the entire caption.

## Walk through the sample

1. The same backend admits `Gate` and `café` within these sample budgets but reports different byte lengths.

2. Three café accents as `ééé` use three code points and six bytes, so the byte rule rejects the value at five.

## Test the boundaries

- [point-versus-byte](tests/point-versus-byte.srp): Equal point counts need not have equal byte counts.

- [priority-and-empty](tests/priority-and-empty.srp): Proves stable error priority without substituting for byte admission tests.

## Extend the project

1. Add composed and decomposed forms of a display label and compare what this contract guarantees without normalization.

2. Add a very low byte budget and test that rejected text is returned whole, not truncated.

## Reading the files

- [`src/domain.srp`](src/domain.srp) owns decisions and their documented return values.
- [`src/main.srp`](src/main.srp) feeds fixed data to the domain and prints the report.
- [`scarp.project`](scarp.project) describes the application entry and has no dependencies.

## Debugging checklist

- Verify the installed compiler before treating a syntax difference as an exercise failure.
- If a boundary test fails, check the state change and the returned value separately.
