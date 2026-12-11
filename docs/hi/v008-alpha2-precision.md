# सटीकता का अभ्यास: मीडियन और क्वांटाइल

[अंग्रेज़ी गाइड](../../tutorials/v008-alpha2-precision/README.md) · [Scarp v0.0.8-alpha.2 prerelease](https://github.com/scarp-lang/scarp/releases/tag/v0.0.8-alpha.2)

इस अलग अभ्यास के लिए प्रकाशित Scarp **v0.0.8-alpha.2** उपयोग करें।
यह मुख्य क्रमांकित पाठों का अलग `v0.0.6-alpha.20` लक्ष्य नहीं बदलता।
ब्राउज़र में कोड नहीं चलता; परिणाम अपने कंप्यूटर पर जाँचें।

## बहुत छोटे मान

Binary64 का सबसे छोटा धनात्मक subnormal एक इकाई है। उसका छोटा
print रूप `5e-324` और दो इकाइयों का रूप `1e-323` है। ये दशमलव
संख्याएँ exact मान लिखने का दावा नहीं करतीं।

1 और 2 इकाइयों के बीच का midpoint 1.5 इकाई है। दोनों ओर की दूरी
बराबर होने पर सम प्रतिनिधि चुना जाता है; यहाँ परिणाम 2 है।
2 और 3 इकाइयों के बीच का midpoint भी 2 पर round होता है।
तीन मानों में 0.25 और 0.75 quantile की ranks क्रमशः 0.5 और 1.5
हैं। मीडियन और क्वांटाइल मूल vector को नहीं बदलते।

## बड़े मान और गलत inputs

दो बड़े finite मानों का जोड़ overflow कर सकता है, लेकिन उनका
midpoint फिर भी finite हो सकता है। उदाहरण Boolean comparisons से
परिणाम जाँचता है। Endpoint quantiles (0 और 1) सबसे छोटा और सबसे बड़ा
मान लेते हैं।

खाली vector या 1.25 जैसे fraction का type सही हो सकता है, पर
`scarp exec` `E0034` देता है। जाँचें कि failing program पिछला
लिखा हुआ stdout बाहर नहीं भेजता है। सही fraction 0 से 1 तक है,
दोनों छोर शामिल हैं।

```sh
scarp verify tutorials/v008-alpha2-precision/tiny-midpoints.srp
scarp exec tutorials/v008-alpha2-precision/tiny-midpoints.srp
scarp exec tutorials/v008-alpha2-precision/large-midpoints.srp
```
