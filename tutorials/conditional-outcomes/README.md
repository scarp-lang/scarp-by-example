# Conditional outcomes: print now, or keep a value

This is a standalone practice folder, not a change to the numbered course's published compiler target. The examples describe existing syntax. These variants do not require implicit unions.

Run each file with a Scarp compiler that supports `result` and `option`:

```text
scarp verify tutorials/conditional-outcomes/statement.srp
scarp exec tutorials/conditional-outcomes/statement.srp
scarp exec tutorials/conditional-outcomes/result.srp
scarp exec tutorials/conditional-outcomes/optional.srp
```

| Example | What it demonstrates |
| --- | --- |
| [statement.srp](statement.srp) | When the only goal is output, put a print statement in each branch. |
| [result.srp](result.srp) | Store either an integer or a message using explicit cases of the same result type. |
| [optional.srp](optional.srp) | Keep an optional integer and have a helper print only when the number is missing. |

All three print one line, matching their adjacent `.stdout` file. Change `7 > 9` to `7 < 9` and predict which branches and side effects run before executing them.

Note: an expression with an unwrapped integer on one path and an unwrapped string on the other is not an accepted shorthand. The proposed improved error for a directly embedded `print` is reviewed separately in [compiler PR #499](https://github.com/scarp-lang/scarp/pull/499).
