# Default arguments and runtime contracts

[हिन्दी](README.hi.md)

This workshop uses the published [Scarp v0.0.8-alpha.1](https://github.com/scarp-lang/scarp/releases/tag/v0.0.8-alpha.1) compiler, exact source [`1fb543716cdac3ecf99d271a071c3129cfc6ab86`](https://github.com/scarp-lang/scarp/commit/1fb543716cdac3ecf99d271a071c3129cfc6ab86). It does not change the numbered course's compiler pin. The code was written for this workshop rather than copied from a release.

Start with the imported [reservation function](lib/reservation.srp), then run these commands from this workshop directory:

~~~sh
scarp version
scarp verify success.srp
scarp exec success.srp
~~~

`reserve` prints the parameter values it received and returns `start + count`. `reserve(10)` first binds `count = 3`, then evaluates `end = start + count`. The second call supplies all parameters by name in a different order. The third supplies zero for `count` but leaves `end` to its default. Read the [exact six output lines](success.stdout) and predict them before running the program.

## Locate four different failures

For each file, try `scarp verify FILE` first, then `scarp exec --diagnostic-format=json FILE` (replace `FILE` with its name). Static verification succeeds in every case. Execution exits with status 1 and the following diagnostic:

| File | Primary location | What has happened |
| --- | --- | --- |
| [needs-first.srp](needs-first.srp) | E0026 at `needs count >= 0;` | Both preconditions are false; the first failed clause is reported and the body is not entered. |
| [needs-second.srp](needs-second.srp) | E0026 at `needs end >= start;` | The first clause passed and the second prevented the body from starting. |
| [ensures.srp](ensures.srp) | E0026 at `ensures result <= end;` | Preconditions passed and the body returned 14, but the declared maximum was 13. The result never reaches the call's outer `print`. |
| [default-overflow.srp](default-overflow.srp) | E0007 at `+` in the omitted `end` default | Signed integer overflow occurs before the negative count reaches its precondition. Defaults are evaluated before `needs`. |

The diagnostic's `primary` location belongs to the imported library; the `related` location belongs to the call in the entry file. Inspect the structured code, locations, and spans rather than comparing an absolute path or the entire human message. These fixtures include Hindi text before their reported spans, so byte offsets and text columns are deliberately different measures.

Every failure has **empty stdout**, even though each entry file queues a line before calling `reserve`. The postcondition case also ran the body. Standard buffered execution therefore does not let you infer control flow from missing output. This workshop does not use interactive flushes.

**Try it:** In a local copy of `ensures.srp`, change `end: 13` to `end: 14`. Predict both the body's line and the returned value. In a local copy of `default-overflow.srp`, supply `end: 0` explicitly. This skips the overflowing default; the negative count should now fail at the first `needs`.

## Verify from the repository root

Build the pinned compiler source with `cargo build --locked --offline`, then run:

~~~sh
python scripts/verify_alpha1_contracts.py --compiler /path/to/scarp --compiler-source /path/to/pinned-checkout
~~~

The verifier checks the compiler version and source commit, statically verifies all five files, compares exact success stdout, and checks status, empty stdout, diagnostic code and exact primary/related UTF-8 locations for the four errors. The workshop has an independent three-platform workflow; this does not claim verified browser or native-object execution.
