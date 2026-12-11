# Track a signed area on an irregular grid

This workshop targets [Scarp v0.0.8-alpha.2](https://github.com/scarp-lang/scarp/releases/tag/v0.0.8-alpha.2). It does not change the main course's compiler target. From this directory:

```text
scarp verify irregular-grid.srp
scarp exec irregular-grid.srp
```

Four readings at times 0, 1, 3, and 7 give three intervals. Predict each result before running the example:

| Interval | Width | Slope | Signed area |
| --- | ---: | ---: | ---: |
| 0 → 1 | 1 | 4 | 0 |
| 1 → 3 | 2 | 1 | 6 |
| 3 → 7 | 4 | −2.5 | −4 |

Slope divides the change in the reading by the interval width. The trapezoid area multiplies the width by the average of the two endpoint readings. This treats the reading as a straight line between samples; it does not recover what actually happened between measurements.

`sample_slopes` returns one number per interval. `sample_cumulative_area` starts at zero and returns one running total per coordinate: `[0.0, 0.0, 6.0, 2.0]`. The last value matches `sample_area`. A negative contribution can make the cumulative result go down. For time in seconds and a reading in watts, the area is in joules and the slope is in watts per second.

Try changing the last reading from −6 to −4. Predict which slope changes and why the last interval's area becomes zero.

Finally, run `scarp verify duplicate-grid.srp` and then `scarp exec duplicate-grid.srp`. Static verification accepts the types. Execution rejects the repeated coordinate with `E0034`. Do not sort coordinates alone: each reading belongs to its original coordinate.

## हिंदी

समय के बीच का अंतर बराबर होना ज़रूरी नहीं है, लेकिन समय हर बार बढ़ना चाहिए। हर अंतराल की चौड़ाई निकालें। दोनों सिरों की readings का औसत लेकर उसे चौड़ाई से गुणा करें: यही उस अंतराल का signed area है। इस गणना में दो readings के बीच सीधी रेखा मानी जाती है।

`sample_slopes` हर अंतराल की ढलान देता है। `sample_cumulative_area` शून्य से शुरू होकर हर समय तक का कुल क्षेत्रफल देता है। आखिरी अंतराल का योगदान −4 है, इसलिए कुल 6 से घटकर 2 हो जाता है। `sample_area` सीधे अंतिम कुल देता है।

आखिरी reading को −6 से −4 करके अपना अनुमान जाँचें। फिर `duplicate-grid.srp` चलाएँ: `verify` प्रकारों की जाँच पास करता है, लेकिन `exec` बार-बार आने वाले समय को `E0034` से रोकता है।

## Replay the checks

Run `python verify.py /path/to/scarp`. The checker compares the positive output byte for byte, checks the runtime diagnostic and verifies the formula on additional exact dyadic inputs.
