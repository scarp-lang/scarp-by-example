# Static types without running the expression

This optional workshop uses **[Scarp v0.0.8-alpha.4](https://github.com/scarp-lang/scarp/releases/tag/v0.0.8-alpha.4)**, release source commit [`cab97eb`](https://github.com/scarp-lang/scarp/tree/cab97ebfdc0c367c0469a6effd5ce591cd787e97). It is separate from the numbered course and does not change its compiler requirement.

Start by predicting each output line from [main.srp](main.srp), then use the release binary to check:

```sh
scarp version
scarp verify tutorials/static-type-workshop/main.srp
scarp exec tutorials/static-type-workshop/main.srp
python3 tutorials/static-type-workshop/verify.py /absolute/path/to/scarp
```

The final command checks the release version, static acceptance, byte-exact [stdout](main.stdout), and the two rejection exercises. Run from the repository root, and keep [describe.srp](describe.srp) beside the main file so the relative import resolves.

1. **Read the structure.** The samples are a fixed array of two heterogeneous tuples. The full type describes the pair’s member types and the array’s length. Replace one row with a different member type and predict whether the compiler accepts the array.
2. **Follow the generic.** `types.describe` is the same generic function on both calls, but each specialization resolves its own input type. Try a decimal expression: `types.describe(0.25d)`.
3. **Separate checks from effects.** `type_of(capture())` is `integer` without printing anything inside `capture`. The next line runs `capture()` normally. Likewise, `type_of(5 / 0)` reports `integer` without dividing. To see the difference, substitute `print(5 / 0)`.
4. **Don’t skip static checking.** [missing-binding.srp](missing-binding.srp) and [invalid-expression.srp](invalid-expression.srp) must fail verification. The compiler still resolves names, operand types, and effect restrictions. `type_of` produces human-readable text, not a runtime cast, type token, or reflection API.

## हिन्दी

पहले हर पंक्ति का आउटपुट अनुमान से लिखिए, फिर `scarp verify` और `scarp exec` चलाइए। `type_of(expr)` कम्पाइलर से अभिव्यक्ति का प्रकार पूछता है। यह अभिव्यक्ति को चलाता नहीं है। इसलिए `type_of(5 / 0)` का आउटपुट `integer` है, लेकिन सीधे `5 / 0` चलाने पर त्रुटि आएगी।

ऐरे के प्रकार में उसकी लंबाई भी दिखती है। `types.describe` को अलग-अलग प्रकार के मान देने पर कम्पाइलर हर कॉल के लिए उसका प्रकार तय करता है। गलत नाम या गलत प्रकार वाली अभिव्यक्ति फिर भी अस्वीकार होती है। दोनों गलत उदाहरणों की जाँच `verify.py` करता है।
