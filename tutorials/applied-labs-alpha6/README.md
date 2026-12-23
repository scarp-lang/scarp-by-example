# Applied labs for Scarp v0.0.8-alpha.6

Learn to turn a rule into a runnable application and verify its behavior. These
fictional exercises are separate from the numbered historical course. They use
the published **v0.0.8-alpha.6** interpreter and have no dependencies, accounts,
or live data. Every lab keeps the application logic and its entry point separate.

## Pick a project

| Project | Practice | Guide |
| --- | --- | --- |
| Inventory reservations | State transitions and rollback on failed requests | [English](inventory-reservations/README.md) · [हिन्दी](inventory-reservations/README.hi.md) |
| Room bookings | Half-open intervals and contact at exact boundaries | [English](room-bookings/README.md) · [हिन्दी](room-bookings/README.hi.md) |
| Credit allocation | Integer conservation with deterministic remainder assignment | [English](credit-allocation/README.md) · [हिन्दी](credit-allocation/README.hi.md) |
| Dispatch window | Calendar rollover and an exclusive daily cutoff | [English](dispatch-window/README.md) · [हिन्दी](dispatch-window/README.hi.md) |
| Reading quality | Admission ranges and explicit missing aggregates | [English](reading-quality/README.md) · [हिन्दी](reading-quality/README.hi.md) |
| Receipt rounding | Decimal arithmetic and two accounting policies | [English](receipt-rounding/README.md) · [हिन्दी](receipt-rounding/README.hi.md) |
| Shift coverage | Immutable maps and absent versus zero-valued slots | [English](shift-coverage/README.md) · [हिन्दी](shift-coverage/README.hi.md) |
| Archive capacity | Exact BigInt quotient/remainder without narrowing | [English](archive-capacity/README.md) · [हिन्दी](archive-capacity/README.hi.md) |
| Translated badges | Independent code-point and UTF-8 storage budgets | [English](translated-badges/README.md) · [हिन्दी](translated-badges/README.hi.md) |
| Meter rollover | Minimum forward distance, inclusive cap, and reset ambiguity | [English](meter-rollover/README.md) · [हिन्दी](meter-rollover/README.hi.md) |
| Sensor slot repair | Non-destructive fixed-array repair with qualified neighbors | [English](sensor-slot-repair/README.md) · [हिन्दी](sensor-slot-repair/README.hi.md) |
| Library holds | FIFO intent, rejected transactions, and event replay | [English](library-holds/README.md) · [हिन्दी](library-holds/README.hi.md) |
| Quality rechecks | Bounded observation loops and terminal outcomes | [English](quality-rechecks/README.md) · [हिन्दी](quality-rechecks/README.hi.md) |
| Tournament rank | Three-stage lexicographic ranking, mirrored calls, and neutral ties | [English](tournament-rank/README.md) · [हिन्दी](tournament-rank/README.hi.md) |
| Classroom remixes | Map reconciliation, untrusted measurements, and explicit conflicts | [English](classroom-remixes/README.md) · [हिन्दी](classroom-remixes/README.hi.md) |
| Field notes | Nested lists and observation-weighted bounded aggregation | [English](field-notes/README.md) · [हिन्दी](field-notes/README.hi.md) |
| Service options | Multi-objective dominance without a hidden weighted ranking | [English](service-options/README.md) · [हिन्दी](service-options/README.hi.md) |
| Tiered work credits | Progressive unit bands and a distinct refusal state | [English](tiered-work-credits/README.md) · [हिन्दी](tiered-work-credits/README.hi.md) |
| Club ballot accounting | Ballot admission, abstention and explicit ties | [English](club-votes/README.md) · [हिन्दी](club-votes/README.hi.md) |
| Capacity snapshots | Successful atomic multi-resource allocations | [English](capacity-snapshots/README.md) · [हिन्दी](capacity-snapshots/README.hi.md) |
| Shift handovers | A safe event state machine with an explicit problem flag | [English](shift-handovers/README.md) · [हिन्दी](shift-handovers/README.hi.md) |
| Units and offsets | Affine Decimal unit conversion and domain validation | [English](units-and-offsets/README.md) · [हिन्दी](units-and-offsets/README.hi.md) |
| Dependency windows | Acyclic local schedules and critical-path timing | [English](dependency-windows/README.md) · [हिन्दी](dependency-windows/README.hi.md) |
| Survey coverage | Independent exact rational coverage buckets | [English](survey-coverage/README.md) · [हिन्दी](survey-coverage/README.hi.md) |
| Token ledger | Explicit immutable version checks before updating one record | [English](token-ledger/README.md) · [हिन्दी](token-ledger/README.hi.md) |
| Rolling median | Deterministic noise filtering without inventing edges | [English](rolling-median/README.md) · [हिन्दी](rolling-median/README.hi.md) |

Start with **Room bookings** if you already know functions but want to learn how
to choose a boundary test. Start with **Inventory reservations** if you want to
practice preserving state when an operation is rejected. **Receipt rounding**
and **Shift coverage** are independent follow-ups, not prerequisites.

### How to work through a lab

1. Read the rules without reading the domain implementation.
2. Predict each output line; make a note when a rejected operation should
   leave its input unchanged.
3. Run the app and compare it to the checked-in output.
4. Read the focused project tests. Identify whether each test proves a
   successful result, rejection, state preservation, or a combination.
5. Try a practice change on your own branch, record a failing test under the
   old implementation, then update the business rule and output fixture.

किसी एक प्रोजेक्ट का हिन्दी गाइड खोलें। पहले नियम पढ़ें और अपेक्षित आउटपुट
खुद लिखें। फिर ऐप चलाकर नतीजा मिलाएँ। गलत या सीमा पर दिए गए मानों के लिए
अलग टेस्ट लिखें। पुराना कोर्स और ये प्रोजेक्ट अलग कंपाइलर संस्करणों के लिए हैं।

## Verify more than one project

Download the appropriate platform release from the
[compiler release page](https://github.com/scarp-lang/scarp/releases/tag/v0.0.8-alpha.6).
Check the archive against the companion checksums from GitHub before extracting.
From this repository's root with Python 3 installed:

```text
python scripts/verify_applied_labs.py /absolute/path/to/scarp
python scripts/verify_applied_labs.py C:/absolute/path/to/scarp.exe --only receipt-rounding --only shift-coverage
```

This runner checks the precise compiler version, manifests, relative test
inventory, static verification, both explicit and implicit entry-point
launches and exact UTF-8 stdout, followed by the Scarp project tests. It does
not run historical examples or publish a site.
