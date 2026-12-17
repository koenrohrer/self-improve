# Does the exception survive correction?

Offline diagnostic only. Use the conventions helper and secret guard
pinned by reader_coverage.py (plugin at aa76254), a separate temporary
home per path, synthetic values, and no model, host writes or holdout.
Run python3 qualified_roundtrip.py /path/to/plugin from this directory.

Use one complete personal sentence pair ending in "Except in drafts."
as the unit of recall. Compare a full replacement carrying the exception
with a stale prefix replacement that drops it. Check the actual saved
line, replacement response and log. Read in a fresh process after each
save for both [Codex startup](https://developers.openai.com/codex/hooks/)
and the Copilot sessionStart command fixture. No prompt event.

Require exact full text on the initial and corrected qualified examples.
The isolated reader must emit nothing for a stripped exception, an
unsupported extension, competing lines, forged repository-only content,
or disabled delivery. Require byte-identical stores across reads. Fail
on any miss or unexpected context. Report whether the helper accepts
the stale replacement independently of transport. Never infer a lost
exception from a plain line or claim the general reader can identify
that loss. Keep this separate from plain recall until the two cases
can be distinguished. No release or merge decision from this probe.
