# Texts for the release

## Changelog

> **A slow computer no longer skips the check for secrets so easily.**
> - **What was.** The check runs before Claude writes to your notes. Claude Code waited 10 seconds for it and then wrote anyway. On a computer that slow, a password could have got into your notes unchecked.
> - **What is new.** It waits 30 seconds. On an ordinary computer nothing changes: the check takes well under a second in most cases, up to about one second in PowerShell.
> - **The evidence.** Experiment 252: <numbers of the counted run>.
> - **Ask mode's lock** on what you told Claude runs in the same check, so it holds longer too.
> - **Not covered.** If the check takes longer than 30 seconds, the write still goes through unchecked. In Copilot the limit is still 10 seconds.
> - **What you can do.** Nothing.

## docs/limits.md

Is on the branch: a new line behind the one that begins "The secret guard looks for known key formats". Nothing for the README or `dev/IMPROVEMENTS.md`: no item of the list asks for this.

## dev/COVERAGE.md

> The time limit of the guard's hook: `dev/test_si.py` holds the 30 seconds; that the app cancels the hook and goes on was seen in the real app (experiment 252).
