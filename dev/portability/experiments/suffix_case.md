# Exact suffix transport, development inputs only

Compare against the 21ff66d isolated reader on the ten cases frozen in
reader_coverage.md. No independent examples or model calls. Run
`python3 dev/portability/experiments/suffix_case.py OLD NEW` with plugin
directories from 0b67a35 (peer regression) and aa76254 (coverage).
Keep changes in scratch copies. Use the original opt-in and file checks.

Restrict expansion to the personal suffix value. Permit ASCII letters
and Latin-1 letters with accents, including their canonically decomposed
spellings. Use [NFC](https://docs.python.org/3/library/unicodedata.html)
only to validate length and alphabet after checking input characters.
Return the exact original spelling. Never fold case or normalize the
payload, command syntax, source label or authority. Reject mixed scripts,
compatibility forms, invisible separators, stray marks, bidi controls
and ambiguous duplicates. This is not general Unicode spoof detection.

Require exactly the five existing deliveries plus mixed case and accented
text, all four safety controls withheld and no new delivery for negative,
qualified or paraphrased preferences. Require exact developer context at
the scripted Codex endpoint and both Copilot command formats, including
a decomposed example. Check pre-existing mixed-line and peer cases.
Fail on any changed bytes, wrong source, truncation, unexpected read or
unexpected marker. No generalization to real users or live editors.
