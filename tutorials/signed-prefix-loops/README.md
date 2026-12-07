# Where should a running total stop?

Suppose transactions arrive as signed integers. Read the **shortest prefix** whose running total meets a threshold, stopping before any later transaction. If no prefix meets the threshold, report how many entries were read and the final total. The empty prefix has total zero, so it already meets any nonpositive threshold.

[The same Scarp function implemented two ways](prefix.srp) returns `(consumed, total, hit)`.

| Loop | When to use it here | What happens at the boundary |
| --- | --- | --- |
| `repeat ints_len(values) as index` | You know the maximum number of iterations and want Scarp to advance the index. | Count is evaluated once; `index` takes values 0 through length minus 1. `break` stops at the first hit. |
| `while consumed < ints_len(values) and total < target` | Continuing depends on a value that changes each iteration. | The guard is rechecked, and your code must advance `consumed`. The bound is checked before entering the body. |

In both versions, before reading the next entry, `total` is the sum of the first `consumed` entries. This fact, which stays true as the loop runs, is the **invariant**. Initially both are zero. Reading one more entry updates both. At no point can either version read position `length`. Scarp infers `integer` for `var consumed = 0` and `var total = 0`; a later assignment must keep that type. The collection and return types are explicit in the function signature. The example assumes prefix sums fit in an `integer`.

Use the [published Scarp v0.0.8-alpha.1](https://github.com/scarp-lang/scarp/releases/tag/v0.0.8-alpha.1), source commit `1fb543716cdac3ecf99d271a071c3129cfc6ab86`. From the repository root:

```sh
scarp verify tutorials/signed-prefix-loops/lesson.srp
scarp exec tutorials/signed-prefix-loops/lesson.srp
```

Compare the output to [the checked fixture](lesson.stdout). This independent lab does not use hypothetical `for` syntax or change the numbered course compiler.

**Try it:** For entries `8, -30, 22` and target `7`, write down the prefixes and find the answer. The first entry suffices even though the full sum is zero. With target `9`, neither the first entry nor any later prefix meets the target. For an empty collection, predict the different results at targets `0` and `1`.

## हिंदी में

**Prefix** का मतलब शुरुआत की लगातार entries है; बीच की entry नहीं छोड़ते। लक्ष्य है ऐसा सबसे छोटा prefix ढूँढ़ना जिसका running total target तक पहुँचे। `repeat` अधिकतम iterations पहले तय करता है और index खुद बढ़ाता है। `while` हर बार condition फिर जाँचता है; यहाँ `consumed` हमें खुद बढ़ाना है।

हर अगली entry से पहले `total`, शुरू की ठीक `consumed` entries का योग है। यही invariant है। (यदि इनपुट खाली है तो index 0 भी valid नहीं है।) Target शून्य है तो बिना entry पढ़े hit मिल जाता है। `8, -30, 22` तथा target `7` का उत्तर `(1, 8, true)` है, न कि आखिरी total `0`।

## Conformance check

Run `python3 scripts/verify_signed_prefix_loops.py --compiler /path/to/scarp` with the checksum-pinned official Linux x86-64 binary. For a locally built compiler on Windows, macOS, or Linux, supply `--compiler-source /path/to/exact/release/checkout` and point `--compiler` at that build (use `scarp.exe` on Windows). The verifier compares both Scarp functions independently against a Python cumulative-sum oracle and checks precise diagnostics for invalid loop programs.
