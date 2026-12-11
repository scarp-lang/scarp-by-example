# Quotes, raw text, and nested comments

[हिन्दी में पढ़ें](../../docs/hi/text-boundaries.md) · [Scarp v0.0.8-alpha.2](https://github.com/scarp-lang/scarp/releases/tag/v0.0.8-alpha.2)

Use this optional workshop with the published v0.0.8-alpha.2 interpreter
(commit `65dd873ef80347ca31b29b2e0e7b3d798337a568`). It does not replace
the numbered course or change its compiler pin.

## 1. Predict what will be printed

Run the two files from the repository root:

```sh
scarp verify tutorials/text-boundaries/fenced-label.srp
scarp exec tutorials/text-boundaries/fenced-label.srp
scarp exec tutorials/text-boundaries/nested-comments.srp
```

- In [fenced-label.srp](fenced-label.srp), notice three ways to store text.
  In a normal string, `\"` inserts a quote. In a one-line raw string
  `r"..."`, backslashes are literal. A fence such as `r##"..."##`
  also lets you keep line breaks and quotes without writing escapes.
  Here the body contains `"Scarp"#`: one hash after a quote does **not**
  close a two-hash fence. The closer is a quote followed by two hashes.
- The strings `// literal text` and `/* literal text */` inside the
  fence print as written; neither is a comment. The final line is
  `78 89`: `text_len` counts Unicode scalars, while `text_bytes` counts
  UTF-8 bytes. The two values differ for the Hindi and emoji text.
- In [nested-comments.srp](nested-comments.srp), the inner `*/` only
  closes the inner comment. After the outer comment closes, the
  declaration is read normally. In `84/**//2`, the empty block comment
  ends at its first `*/`; the remaining slash is division, so the result is
  `42`. If that spelling is hard to read, prefer `84 / 2` in real code.

Check your predictions against [fenced-label.stdout](fenced-label.stdout)
and [nested-comments.stdout](nested-comments.stdout).

## 2. Fix the open delimiter

Try the deliberately invalid files separately with
`scarp verify --diagnostic-format=json PATH`. They are not numbered
course examples.

| File | Expected diagnostic | What to change |
| --- | --- | --- |
| [unclosed-comment.srp](diagnostics/unclosed-comment.srp) | E0092 at line 2, column 1 | Add `*/` on its own line after the note. |
| [unclosed-fence.srp](diagnostics/unclosed-fence.srp) | E0002 at line 2, column 19 | Add `"##;` on the next line; the semicolon ends the binding. |

Neither file prints the preceding `print("not emitted")` when executed.
The lexer must accept the whole source before execution begins. A raw fence
allows one through sixteen hashes; using seventeen is rejected as E0093.

## 3. Replay the evidence

Download the unmodified official
`scarp-0.0.8-alpha.2-x86_64-unknown-linux-gnu.tar.gz` from the release linked
above, then run on Linux x86-64 with Python 3.9 or newer:

```sh
python3 tutorials/text-boundaries/verify.py --package /path/to/scarp-0.0.8-alpha.2-x86_64-unknown-linux-gnu.tar.gz
```

The checker verifies the archive and packaged source identity. It then checks
static verification, exact stdout before and after the suggested repairs, all sixteen fence widths with CRLF in the
body, and the diagnostic code and position for each rejected source.
This is a local workshop, not an online interpreter or a course release.
