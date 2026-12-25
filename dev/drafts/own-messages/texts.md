# Texts for the release

## If all conditions hold

### Changelog

> ### When the plugin asks before saving: only what you said yourself counts
> - **What was wrong.** Claude Code and other sessions send messages of their own into a session. The reminder already left them out, but the check for your answer still took some of them for yours: a "forget the note about ..." in one could pass as your request, and one that came after your yes made the check miss that yes. And when Claude asked a question that was simply called "response", your answer to it could pass for a reply to everything.
> - **Now** both go by the same list, and messages from another session's agent are on it. A reply of yours is read only where Claude Code writes one.
> - **When in doubt the line stays:** answers the check cannot read count as a no.
> - **The evidence.** <the numbers of the counted run>
> - **Not covered.** <what is left of "Not tested" in the plan>

Script checks: `dev/test_si.py` has 4 more.

### docs/limits.md, the line on messages that Claude Code or another session sends

"(since 0.2.135, experiment 278)** get no reminder and are no answer of yours." becomes:

> (since 0.2.135, experiment 278; in every check for your answer since <version>, experiment 289)** get no reminder and are no answer of yours.

### dev/IMPROVEMENTS.md, row 59

> **done** in <version> (experiment 289), by script; no session with the real app

## If a condition does not hold

Nothing goes out: no changelog entry, and docs/limits.md stays. dev/IMPROVEMENTS.md, row 59: open, "a repair was tried and did not hold (experiment 289: <the condition, with its number>)".

## README.md

Nothing.
