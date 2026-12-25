# Diagnose a Scarp program on alpha.9

Use the [published Scarp v0.0.8-alpha.9 package](https://github.com/scarp-lang/scarp/releases/tag/v0.0.8-alpha.9), then confirm `scarp --version` before running these commands. Run them from this tutorial directory.

| Command | Expected behavior |
| --- | --- |
| `scarp verify --diagnostic-format=json type-error.srp` | Exit 1; E0015 on stderr. The declared integer type and the supplied string disagree. |
| `scarp verify --diagnostic-format=json runtime-error.srp` | Exit 0 and no output. Verify does not calculate the division. |
| `scarp exec --diagnostic-format=json runtime-error.srp` | Exit 1; E0008 on stderr, no stdout. The divisor evaluates to zero. |
| `scarp exec fixed.srp` | Exit 0; stdout is `4` followed by a newline. |

In the first diagnostic, `primary.span` is `[24, 31]` in UTF-8 bytes, while the source position runs from column 25 to column 31. The quoted string has one character that takes two bytes. Notice the related location for the type annotation. Leave the file in UTF-8.

Try replacing the integer annotation with `string` and running the program again. Then run `scarp explain E0015` to compare the general explanation with this exact diagnostic. These are isolated alpha.9 fixtures, not a change to the course's global compiler baseline.

Run the local regression from this directory with `python -B check.py`.
