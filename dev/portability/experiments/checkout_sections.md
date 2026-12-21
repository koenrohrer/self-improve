# F67. Recover reviewed checkout rows under ordinary titles

Question: does a managed marker or Notes title hide helper rows in an
approved CLAUDE.local.md? Compare the frozen active_topics.select baseline
to an independent opt-in preprocessing variant. No runtime enablement.
Use edd58cd helper-written rows in ignored untracked files in a disposable
Git root and the existing host + root + digest check. Both command formats.

Require recovery below the exact marker, single-line comments, Notes,
Project notes and Self-improve headings, and after matched top-level
backtick or tilde fences and standalone multiline comments. Preserve line
numbers and skipped counts. Never promote checkout rows to personal.
Reject rows inside fences or comments, including unclosed blocks, wrong
closers, changed digest and other roots. Keep unknown sections including
Examples and Archive closed for the rest of the file. Preserve personal
behavior. This narrower alternative to skipping every title avoids
reviving retired rows. Follow [CommonMark fence rules](https://spec.commonmark.org/0.31.2/#fenced-code-blocks)
for the supported top-level subset. No general Markdown or provenance
guarantee. Failure of any control rejects this candidate. No model run.
