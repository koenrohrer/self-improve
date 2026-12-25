# Texts for the release

## If all conditions hold

### Changelog

> ### When the plugin asks before saving: what you say while allowing or refusing something is heard
> - **What was wrong.** When Claude Code asks about a command, a file change or a plan, you can add words to your answer. The check did not read them, so an earlier "yes" still passed after "no, leave them alone".
> - **Now** a no in such words keeps the line, and so does any refusal you give a reason for. A yes in them alone allows nothing.
> - **When in doubt the line stays,** also when you refused something else: Claude asks about the line again.
> - **The evidence.** <the numbers of the counted run>
> - **Not covered.** <what is left of "Not tested" in the plan>

Script checks: `dev/test_si.py` has 3 more.

### docs/limits.md, the line on ask mode

"Words added when a command, a file change, a plan or the questions are allowed or refused are not read: an earlier yes may still pass after them." becomes:

> Words added when a command, a file change, a plan or the questions are allowed or refused can stop a change and not allow one (since <version>, experiment <number>).

### dev/IMPROVEMENTS.md, row 58

> **done** in <version> (experiment <number>)

Only if condition 5 also shows a no with words to a command and to a plan as the real app records them. Otherwise "part done", with what was not seen.

## If a condition does not hold

Nothing goes out: no changelog entry, and docs/limits.md stays. dev/IMPROVEMENTS.md, row 58: open, "a repair was tried and did not hold (experiment <number>: <the condition, with its number>)".

## README.md

Nothing.
