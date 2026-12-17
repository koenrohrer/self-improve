# Whole-line development probe for F64 and F65

Use new synthetic controls only. Do not run either independent set.
Run python3 test_whole_lines.py /path/to/plugin with aa76254. Keep
the startup contract read-only and the 8192 UTF-8 byte frame limit.
Use the consent check in test_delivery. No editor, model or host writes.

Carry complete managed records in separate user and observation arrays,
with repository data in its own field. Preserve the exact text through
JSON decoding. No grammar for what the preference means. Reject
ambiguous provenance, unsafe controls, example sections and malformed
records. Keep the physical line numbers of skipped entries in a bounded
notice outside context, including observations. State when no personal
lines loaded. Do not promote repository text, even alone.

Require helper round trips with conditional prose, non-ASCII and
checks, rejection of damaged and ambiguous records, exact frame limit
and one-byte overflow, later eligible rows after a refusal, and no
lookup without opt-in. Fail on any mutation, omitted warning, partial
record or authority change. These are command shapes only. Keep the
reader separate from the released code. A pass permits freezing for
Fable's second set, never shipping or live inference.
