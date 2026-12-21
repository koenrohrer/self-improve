# F66 Copilot startup command comparison

Follow the [GitHub command contract](https://docs.github.com/en/copilot/reference/hooks-reference)
and reuse the P2b registration parser and strict event filter. Run only
in temporary homes. Use the pinned edd58cd helper, two Git roots with
identical local notes and a synthetic trusted approval outside both.
Require both startup dialects and exec/command invocations to emit
exactly one JSON object with only top-level additionalContext or {}.
Reject mixed identity, repeated keys, non-startup, subagent, false cwd
and prompt events. No userPromptSubmitted fallback.

Require separate counts in local preview, never note text. Check same bytes
in another checkout, change after review, revocation, old consent, private
topic exclusion and restoration. Reject any stderr, unexpected fields,
echoed prompt or persistent state change. This exercises actual subprocesses
against synthetic inputs only. It cannot show editor discovery or consumption.
