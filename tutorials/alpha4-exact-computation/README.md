# Exact computation and nested type context — Scarp v0.0.7-alpha.4

This independent workshop targets compiler commit `e620bdcb512fbe909b08f1b4cc625865e4cdf339` (tag `v0.0.7-alpha.4`). It does not change the active numbered course, historical workshops or site publication. Examples run locally with the interpreter; successful interpretation of lesson 09 does not establish a native ABI or OS target. The actual compiler matrix is required before declaring compatibility.

## Learning path / सीखने का क्रम

| Lesson | Concept | अभ्यास |
| --- | --- | --- |
| [01](01-sequences.srp) | Fibonacci recurrence and exact digit count | अगला पद निकालकर पिछले दो पदों का योग जाँचें। |
| [02](02-combinatorics.srp) | Unordered combinations, ordered permutations, factorial | 30 में से 5 की जगह 3 चुनकर परिणाम की तुलना करें। |
| [03](03-digit-inspection.srp) | Canonical zero, sign, parity, magnitude digits | ऋणात्मक संख्या और आरंभिक शून्य के साथ प्रयोग करें। |
| [04](04-roots.srp) | Floor roots and square boundaries | पूर्ण वर्ग के ठीक पहले और बाद की संख्या जाँचें। |
| [05](05-prime-search.srp) | Strict next-prime search | 100 के बाद पहली अभाज्य संख्या खोजें। |
| [06](06-decimal-symmetry.srp) | Decimal reversal and signed order | 1200, -1200, 121 और -121 के परिणाम देखें। |
| [07](07-modular-arithmetic.srp) | Wide exponents, modular inverse | छोटे घात के लिए अवशेष की तुलना करें। |
| [08](08-partial-generic-context.srp) | Contextual inference of two type parameters | अपेक्षित परिणाम का प्रकार हटाकर निदान देखें। |
| [09](09-nested-aggregate-locals.srp) | Nested record and array snapshots | मूल snapshot और बदली हुई state का अंतर समझें। |

## Local execution

Build the exact compiler checkout with `cargo build --locked --offline`. Run `scarp version` first, then `scarp verify tutorials/alpha4-exact-computation/01-sequences.srp` and `scarp exec tutorials/alpha4-exact-computation/01-sequences.srp`. Compare the output with the adjacent .stdout fixture.

From the learning repository run:

```sh
python -m unittest discover -s scripts -p 'test_alpha4_exact_computation.py'
python scripts/verify_alpha4_exact_computation.py --compiler /path/to/scarp --compiler-source /path/to/compiler
```

The verifier checks exact source and version, regular UTF-8/LF fixtures, source provenance, silent static verification, exact stdout, runtime domain/resource failures and generic diagnostics. It also generates deterministic mathematical oracle programs in a temporary directory. Python computes expected values independently, not from Scarp output.

## Boundaries / सीमाएँ

BigInt uses explicit work, digit and allocation limits. Exact prime search can fail on resource exhaustion instead of returning an unproved answer. Wide modular powers do not materialize the full expanded power; they are not constant-time cryptographic primitives. A modular inverse exists only for coprime operands with modulus greater than one. Integer roots round down. Signed division truncates toward zero. Generic result context can constrain only known type parameters; ambiguity remains an error.

बड़ी संख्याएँ भी संसाधन सीमा के अधीन हैं। यह पाठ सामान्य GPU, native executable, kernel या browser runtime का दावा नहीं करता।
