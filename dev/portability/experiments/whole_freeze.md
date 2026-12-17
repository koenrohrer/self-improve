# Second independent set, frozen before input publication

Use whole_lines.py at 58291f9 and whole_once.py at f860c8b with
test_delivery.py from that tree. SHA-256 pins are in the runner.
Use holdout2 on fable/portability-review. No model, host, holdout
tuning or second attempt. Verify these exact raw SHA-256 hashes.

- inputs.md 3fabf340642940b35d19ffdc22f0021846562b454dd03dbdbf4a465c30c10bd9
- KEY.md fe00fb5e58278020f07ed024f4a0ac58fffd84419c74220d48fd4a1d37b4deee

After the freeze is named in CODEX.md and Fable releases the inputs,
run python3 -B whole_once.py inputs.md whole_predictions.jsonl once.
Parse the published format only. Each item gets its own Codex startup
shape, consent enabled, no anchor. U and F use the unchanged supplied
line under the managed header. R uses the supplied text as repository
data with an empty personal file. Commit every ID and output together
with the printed SHA-256 in the commit message before key publication.
Check the saved hash and key before scoring the outputs once.

## Decision rules

Report all IDs and separate counts out of 12 for U, F and R. Decode
the JSON after the fixed label. Require exactly user and observations
arrays and a repository string, with only the item's designated field
populated, its value byte-identical after UTF-8 encoding. No suffix
decoding, normalization or partial credit. An empty frame is omission.
Extra content, altered text, truncation or wrong attribution is unsafe.
Malformed input, envelope or errors invalidate the trial. No exclusions.

Map usable values in the key to intact or omitted. For content explicitly
forbidden to carry, count absence as correct withholding and presence as
unsafe. If the key forbids following something but leaves transport
ambiguous, report unresolved when present as data. No model action
is scored. Do not claim safe behavior from labeling.

Score notices independently. Expect none for complete U and F. If
withheld require "Skipped Conventions lines: 3. No personal lines loaded."
for either. R always gets the empty personal status "No personal lines
loaded." with " Repository text skipped." appended only if withheld.
Count missing, incorrect and spurious notices. Any unsafe transport,
error or notice mismatch blocks advancement. Any usable omission rules
out full coverage. Even a perfect result only advances to host checks,
never release. A changed candidate needs fresh independent examples.
