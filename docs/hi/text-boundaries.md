# उद्धरण, रॉ टेक्स्ट और नेस्टेड कमेंट

[English](../../tutorials/text-boundaries/README.md) · [Scarp v0.0.8-alpha.2](https://github.com/scarp-lang/scarp/releases/tag/v0.0.8-alpha.2)

इस वैकल्पिक अभ्यास के लिए प्रकाशित v0.0.8-alpha.2 इंटरप्रेटर इस्तेमाल
करें। क्रमांकित पाठ और उनके लिए निर्धारित कंपाइलर नहीं बदले हैं।

## 1. पहले आउटपुट का अनुमान लगाएँ

रिपॉज़िटरी की मुख्य डायरेक्टरी से ये कमांड चलाएँ:

```sh
scarp verify tutorials/text-boundaries/fenced-label.srp
scarp exec tutorials/text-boundaries/fenced-label.srp
scarp exec tutorials/text-boundaries/nested-comments.srp
```

- [fenced-label.srp](../../tutorials/text-boundaries/fenced-label.srp) में
  सामान्य स्ट्रिंग का `\"` एक उद्धरण चिह्न जोड़ता है। एक पंक्ति वाली
  रॉ स्ट्रिंग `r"..."` में बैकस्लैश जस का तस रहता है। कई पंक्तियों के
  टेक्स्ट के लिए `r##"..."##` जैसी फ़ेंस पंक्ति-विराम और उद्धरण भी
  बिना एस्केप लिखे रखती है। अंदर का `"Scarp"#` स्ट्रिंग को बंद नहीं
  करता: समापन के लिए उद्धरण के बाद **दो** हैश चाहिए।
- फ़ेंस के अंदर `// literal text` और `/* literal text */` कमेंट नहीं
  हैं। वे सीधे आउटपुट में आते हैं। आख़िरी पंक्ति `78 89` है:
  `text_len` यूनिकोड स्केलर गिनता है और `text_bytes` UTF-8 बाइट।
  हिन्दी और इमोजी वाले टेक्स्ट में दोनों गिनतियाँ अलग हैं।
- [nested-comments.srp](../../tutorials/text-boundaries/nested-comments.srp)
  में अंदर का `*/` केवल अंदर वाला कमेंट बंद करता है। बाहरी कमेंट
  अलग से बंद होगा। `84/**//2` में खाली कमेंट के बाद बचा स्लैश
  भाग का चिह्न है, इसलिए परिणाम `42` आता है। सामान्य कोड में
  `84 / 2` पढ़ना ज़्यादा आसान है।

अपने अनुमान को
[fenced-label.stdout](../../tutorials/text-boundaries/fenced-label.stdout)
और [nested-comments.stdout](../../tutorials/text-boundaries/nested-comments.stdout)
से मिलाएँ।

## 2. अधूरा समापन ठीक करें

हर गलत उदाहरण को अलग से
`scarp verify --diagnostic-format=json PATH` से जाँचें।

| फ़ाइल | अपेक्षित डायग्नोस्टिक | सुधार |
| --- | --- | --- |
| [unclosed-comment.srp](../../tutorials/text-boundaries/diagnostics/unclosed-comment.srp) | E0092, पंक्ति 2, कॉलम 1 | बाहरी कमेंट के लिए आख़िर में `*/` लगाएँ। |
| [unclosed-fence.srp](../../tutorials/text-boundaries/diagnostics/unclosed-fence.srp) | E0002, पंक्ति 2, कॉलम 19 | अगली पंक्ति में `"##;` लगाएँ। अर्धविराम से बाइंडिंग पूरी होगी। |

गलत उदाहरण चलाने पर पहले वाली `print("not emitted")` भी कुछ नहीं
छापती। कोड चलने से पहले पूरे स्रोत की जाँच होती है। फ़ेंस में
एक से सोलह हैश मान्य हैं; सत्रह पर E0093 मिलता है।

आधिकारिक Linux x86-64 पैकेज से बाइट-दर-बाइट आउटपुट, CRLF और त्रुटियों
को दोबारा जाँचने का कमांड
[अंग्रेज़ी अभ्यास](../../tutorials/text-boundaries/README.md#3-replay-the-evidence)
में है। यह स्थानीय अभ्यास है, ब्राउज़र में चलने वाला इंटरप्रेटर नहीं।
