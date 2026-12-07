# Safe collection lookups · Scarp v0.0.8-alpha.1

This supplemental workshop uses the [published v0.0.8-alpha.1 compiler](https://github.com/scarp-lang/scarp/releases/tag/v0.0.8-alpha.1), not the compiler for the numbered course. These are interpreter examples; they do not promise native backend support.

| Example | What to look for |
| --- | --- |
| [Playlist](playlist.srp) | `list_get` returns `None` at a negative index or when the index equals the length. |
| [Calibration](calibration.srp) | `array_get` distinguishes a valid zero reading, an out-of-range index, and an empty typed array. |
| [Generic lookup](generic_lookup.srp) | `map_get` keeps the value type, and `K: MapKey` lets one helper accept integer, boolean, and string keys. A present value of `false` is still `Some(false)`. |

From this folder, run `scarp verify playlist.srp` and `scarp exec playlist.srp`. The adjacent `.stdout` files give exact outputs for all three programs. From the repository root:

```sh
python3 scripts/verify_v008_safe_lookups.py --compiler /absolute/path/to/scarp
```

Use the official checksum-pinned Linux x86-64 binary for that command. From Windows or macOS, use the same verifier with a compiler built from the exact released source checkout and add `--compiler-source /path/to/scarp-source` (use `scarp.exe` on Windows).

**Practice:** Before running the programs, predict what changes when you set the second calibration reading to `-1`, remove the preview key, or call `lookup` with a string key on the integer-keyed map. The first is a present reading, the second is missing, and the third is a static type error, not `None`. Unlike an eager fallback argument in `map_get_or`, code placed in a `None` arm runs only when it is selected.

## हिंदी में

`Some(value)` का मतलब है कि मान मौजूद है। `Some(0)` और `Some(false)` भी मौजूद हैं। `None` का मतलब है कि उस index या key पर कोई मान नहीं मिला। गलत **type** देने पर compiler error देता है; उसे `None` नहीं माना जाता।

पहले playlist में index बदलकर परिणाम का अनुमान लगाएँ। फिर calibration में दूसरी reading को `-1` करें: नया मान छपेगा, `unavailable` नहीं।
