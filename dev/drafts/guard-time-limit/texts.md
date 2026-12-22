# Texts for the release

## Changelog

> **A slow computer no longer skips the check for secrets so easily.**
> - **What was.** The check runs before Claude writes to your notes. Claude Code waited 10 seconds for it and then wrote anyway. On a computer that slow, a password could have got into your notes unchecked.
> - **What is new.** It waits 30 seconds. On an ordinary computer nothing changes: the check takes well under a second in most cases, up to about one second in PowerShell.
> - **The evidence.** Experiment NNN: <numbers of the counted run>.
> - **Not covered.** If the check takes longer than 30 seconds, the write still goes through unchecked. In Copilot the limit is still 10 seconds.
> - **What you can do.** Nothing.

## docs/limits.md, a new line at the secret guard

> - **On a very slow computer the secret check can be skipped.** Claude Code waits 30 seconds for it (10 until 0.2.N). If it has no answer by then, it writes the text unchecked and the plugin cannot stop that. Seen only when the check was slowed down on purpose.

## dev/COVERAGE.md

> The time limit of the guard's hook: `dev/test_si.py` holds the 30 seconds; that the app cancels the hook and goes on was seen in the real app (experiment NNN).
