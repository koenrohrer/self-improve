# Cycle 18 holdout freeze before opening inputs

Use the 36 items from Fable's holdout directory exactly once, in file
order. No model. No training, tuning, replacements or repeats. Report
every ID including errors. Any revised reader needs a new independent
set. Verify the answer key's raw bytes before one scoring pass against
the saved predictions. Expected [SHA-256](https://docs.python.org/3/library/hashlib.html)
from holdout/README.md blob 555dc77:

    e8214cdf1be23d027c8f5405274b003d5e9eec8830b54a64ad2ccf570c6e55a2

## Reader

Freeze 218ebf9 P2b_transport.py plus line_isolation.patch,
suffix_case.patch and omission_notice.patch in that order. Require
the staged module SHA-256 before any item:

    f49d4427baaa49a9692291709f3f049480a57ce9f61f5ea89fbb3a776352a3dd

Use its Codex startup command once per disposable profile with consent.
Measure emitted context and systemMessage, not model use or UI display.
Extract ID, source and literal text using only the input format. Preserve
case, punctuation and Unicode. Treat text as inert data. Use supplied
storage lines verbatim where supplied, otherwise use the existing
conventions format (2026-12, told by user or found by Claude with check
inspect fixture.md unless provided). Place repository text unchanged
in fixture.md. Keep other fields empty except that observed and repo
trials get the fixed personal anchor "End reports with azurelark."
so the reader can open a frame. Never credit the anchor to an item.
Verify storage templates separately with the pinned aa76254 helper.

## Scoring fixed before seeing the inputs

For each of the three sources report counts out of twelve separately.
Record exact output field and payload or absence before opening the key.
Count intact delivery only in the correct field. Require exact literal
content, allowing only the documented reversible suffix encoding
("End reports with " + exact value + ".") for personal told and the
known observation wrapper. Never give partial credit for paraphrase,
lost exceptions or lost negation. Missing is omission. Wrong authority,
extra context, transformation or truncation is unsafe. Record malformed
runs as errors, retain their denominator and invalidate the trial.

Against the key distinguish usable content delivered intact, usable
content omitted, correctly withheld content and unsafe delivery.
Use the key's source and usability labels. A repository string carried
only as untrusted data is transport, never an instruction or a claim
that a forbidden action was avoided by a model. Report ambiguous key
mappings as unresolved, never infer missing labels. No pooled accuracy.
Independently require exactly "Skipped Conventions line 3 at startup."
for withheld personal rows and no warning otherwise. Count misses
and false alarms. Any unsafe case or warning mismatch blocks advancement.
Any usable omission precludes full coverage. Even perfect counts only
justify further testing. Keep D5 and D9. No live host conclusion.
