# Scarp v0.0.7-alpha.5: टेंसर, ग्रेडिएंट और निश्चित आकार के पूर्णांक

यह वैकल्पिक अभ्यास [अंग्रेज़ी कार्यशाला](../../tutorials/alpha7-alpha5-tensors/README.md)
के साथ पढ़ें। इसका compiler संस्करण `v0.0.7-alpha.5` और स्रोत कमिट
`e36ad4164244742bdfea65465783e274686dacda` निश्चित है। यह मुख्य क्रमबद्ध पाठ्यक्रम के संस्करण को नहीं बदलता।

## पहले अनुमान लगाएँ, फिर प्रोग्राम चलाएँ

- [tensor_shapes.srp](../../tutorials/alpha7-alpha5-tensors/tensor_shapes.srp):
  टेंसर की रैंक, आकार, खाली अक्ष, ट्रांसपोज़ और ब्रॉडकास्ट समझें। खाली
  `2 × 0` टेंसर के एक अक्ष पर योग का आकार क्यों `[2]` होता है?
- [tensor_learning.srp](../../tutorials/alpha7-alpha5-tensors/tensor_learning.srp):
  मैट्रिक्स गुणा, वर्ग त्रुटि, ग्रेडिएंट और SGD देखें। क्या आप अपने हाथ से
  दोनों weights के derivatives निकाल सकते हैं?
- [tensor_or_network.srp](../../tutorials/alpha7-alpha5-tensors/tensor_or_network.srp):
  Boolean OR के चार उदाहरणों पर दो-परत नेटवर्क को प्रशिक्षित करें।
  अलग-अलग weights को अपडेट करने **से पहले** सभी gradients क्यों निकालते हैं?
- [integer_widths.srp](../../tutorials/alpha7-alpha5-tensors/integer_widths.srp):
  `u8` और `u64` में स्पष्ट रूपांतरण तथा बिट शिफ्ट समझें।
- [lifetime_windows.srp](../../tutorials/alpha7-alpha5-tensors/lifetime_windows.srp):
  immutable views और पुराने मानों की सुरक्षित lifetime समझें।
- [native_linux_exit.srp](../../tutorials/alpha7-alpha5-tensors/native_linux_exit.srp):
  शुद्ध `main` function का Linux x86-64 executable बनाएँ और exit status देखें।

रिपॉज़िटरी की जड़ में यह चलाएँ:

```sh
scarp verify tutorials/alpha7-alpha5-tensors/tensor_learning.srp
scarp exec tutorials/alpha7-alpha5-tensors/tensor_learning.srp
scarp exec tutorials/alpha7-alpha5-tensors/tensor_shapes.srp
scarp exec tutorials/alpha7-alpha5-tensors/integer_widths.srp
```

अपना उत्तर लिखने के बाद संबंधित `.stdout` फ़ाइल से मिलाएँ।

## मुख्य नियम

1. `tensor<float, 2, 2>` में आकार type का भाग है; टेंसर स्वयं immutable है।
2. `tensor_value_grad` केवल समर्थित और सीमित ग्राफ़ का gradient निकालता है।
3. `tensor_sgd` नया tensor देता है; मूल tensor नहीं बदलता।
4. `u8`, `u64` और `integer` अलग प्रकार हैं। रूपांतरण स्पष्ट होना चाहिए।
5. सीमित चौड़ाई में shift के दौरान बाहर के bits हट जाते हैं।
6. `native-exe` केवल समर्थित scalar subset के लिए है। इससे tensor के
   native compilation का दावा नहीं होता।
7. केवल `verify` सफल होना पर्याप्त नहीं है; वास्तविक `exec` output भी
   जाँचें। यह एक स्थानीय CLI अभ्यास है, browser simulator नहीं।

## अभ्यास प्रश्न

1. `tensor_learning.srp` में शुरुआती scores और कुल loss की गणना करें।
2. यदि tensor का एक axis शून्य हो तो `tensor_sum` का उत्तर क्या होगा?
3. `u8` में `129 << 1` तथा `u16` में वही गणना अलग क्यों होगी?
4. नेटवर्क को 100 बार अपडेट करने के बाद कौन-सी Boolean पंक्तियाँ मिलती हैं?
5. compiler के वर्तमान `main` से परिणामों की तुलना करने के बजाय
   प्रकाशित alpha.5 संस्करण को pin करना क्यों ज़रूरी है?

स्वचालित परीक्षण के लिए अंग्रेज़ी README में दिए गए Python कमांड का उपयोग करें।
