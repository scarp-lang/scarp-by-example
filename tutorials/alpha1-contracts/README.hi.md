# डिफ़ॉल्ट आर्ग्युमेंट और रनटाइम अनुबंध

[English](README.md)

यह अभ्यास प्रकाशित [Scarp v0.0.8-alpha.1](https://github.com/scarp-lang/scarp/releases/tag/v0.0.8-alpha.1) पर आधारित है। इस अभ्यास का compiler pin मुख्य पाठ्यक्रम से अलग है।

पहले [reserve फ़ंक्शन](lib/reservation.srp) पढ़ें। इस फ़ोल्डर में ये कमांड चलाएँ:

~~~sh
scarp verify success.srp
scarp exec success.srp
~~~

`verify` सिर्फ़ सोर्स की जाँच करता है, उसे चलाता नहीं। पहली कॉल में `count` नहीं दिया गया है, इसलिए उसका डिफ़ॉल्ट 3 है। अब `end` का डिफ़ॉल्ट `start + count` निकालता है। दूसरी कॉल तीनों मान नाम से देती है, इसलिए न `count` का डिफ़ॉल्ट चलता है, न `end` का। तीसरी कॉल में `count` शून्य है और `end` डिफ़ॉल्ट से तय होता है। चलाने से पहले [आउटपुट की छह पंक्तियाँ](success.stdout) खुद निकालें।

नीचे की हर फ़ाइल पहले `scarp verify FILE` से सफल होती है। फिर `scarp exec --diagnostic-format=json FILE` चलाएँ:

| फ़ाइल | त्रुटि |
| --- | --- |
| [needs-first.srp](needs-first.srp) | E0026। दोनों शर्तें गलत हैं, लेकिन पहली `needs` पर ही कॉल रुकती है। |
| [needs-second.srp](needs-second.srp) | E0026। पहली शर्त पास होती है, दूसरी सही नहीं है। |
| [ensures.srp](ensures.srp) | E0026। फ़ंक्शन 14 निकालता है, लेकिन `end` 13 है, इसलिए परिणाम बाहर नहीं जाता। |
| [default-overflow.srp](default-overflow.srp) | E0007। `end` का डिफ़ॉल्ट निकालते हुए overflow होता है; `needs` तक पहुँचा ही नहीं। |

JSON में `primary` से लाइब्रेरी की विफल शर्त या ऑपरेटर ढूँढें और `related` से entry फ़ाइल में उसकी कॉल। हर विफलता पर stdout खाली है। इसका अर्थ यह नहीं कि फ़ंक्शन का body नहीं चला: `ensures` वाले उदाहरण में body चल चुका था, लेकिन सामान्य buffered execution में उसका आउटपुट प्रदर्शित नहीं हुआ।

**अब खुद करें:** `ensures.srp` की एक कॉपी में `end: 13` की जगह `end: 14` लिखें। अब कौन-कौन सी पंक्तियाँ दिखेंगी? `default-overflow.srp` की एक कॉपी में `end: 0` दें और नयी त्रुटि का स्थान देखें।
