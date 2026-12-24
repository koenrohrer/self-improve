# Texts for the release

## If all conditions hold

### Changelog

> ### When the plugin asks before saving: a note beside an answer is heard
> - **What was wrong.** In Claude Code's questions you can add a note to a single answer. The check did not read it, so a "Yes" with the note "no, leave them alone" passed as a yes.
> - **Now** a no in such a note keeps the line, wherever in the questions it stands. A yes in a note alone allows nothing.
> - **When in doubt the line stays:** with a note among the answers, every no counts, also one to another note.
> - **The evidence.** <the numbers of the counted run>
> - **Not covered.** Not tried with a real model. Words you add when you allow or refuse a command, a file change or a plan are not read by the check.

Script checks: `dev/test_si.py` has 2 more.

### docs/limits.md, the line on ask mode

"A note added to a single answer is not read." becomes:

> A note added to a single answer can stop a change and not allow one (since <version>, experiment <number>). Words added when a command, a file change, a plan or the questions are allowed or refused are not read: an earlier yes may still pass after them.

### dev/IMPROVEMENTS.md, row 6

In place of "a note added to a single answer (`annotations` in the record) is not read":

> a note added to a single answer can stop a change in <version> (experiment <number>). Left: words added when a command, a file change, a plan or the questions are allowed or refused are not read

## If a condition does not hold

Nothing goes out: no changelog entry. In docs/limits.md "A note added to a single answer is not read." stays. dev/IMPROVEMENTS.md, row 6:

> a note added to a single answer (`annotations` in the record) is still not read: a repair was tried and did not hold (experiment <number>: <the condition, with its number>). Also left: words added when a command, a file change, a plan or the questions are allowed or refused

## README.md

Nothing.
