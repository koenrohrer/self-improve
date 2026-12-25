# Texts for the release

## If all conditions hold

### Changelog

> ### When the plugin asks before saving: your "no" counts however long the message before it was
> - **What was wrong (0.2.132 to 0.2.135; the script for PowerShell was not affected).** The check for your answer reads the first 20,000 bytes of a message. When that cut fell inside a letter such as é, は or 🙂, a "no" in that message was not seen, on a Mac, on Linux and in Git Bash. On a Mac it also stopped reading there and missed what you wrote after it. A "yes" from before then still counted, and a line you had told could change.
> - **Now** it reads on. And when the record of the session cannot be read to its end, for whatever reason, nothing is changed and Claude is told why.
> - **The evidence.** <the numbers of the counted run>
> - **Not covered.** <what is left of "Not tested" in the plan>

Script checks: `dev/test_si.py` has 8 more, 6 of them on this change's own faults.

### docs/limits.md, behind "with your last message in Claude Code's record of the session."

> When that record cannot be read to its end, the line stays (since <version>, experiment 294).

### dev/IMPROVEMENTS.md, row 63

> **done** in <version> (experiment 294), by script; no session with the real app

## If a condition does not hold

Nothing goes out: no changelog entry for it, and docs/limits.md stays. dev/IMPROVEMENTS.md, row 63: open, "a repair was tried and did not hold (experiment 294: <the condition, with its number>)". The fault in 0.2.132 to 0.2.135 is then named in docs/limits.md as known.

## README.md

Nothing.
