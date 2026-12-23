# Texts for the release

## Changelog

> ### When the plugin asks before saving: a "no" that closes the questions is heard
> - **What was wrong.** Where Claude Code's questions can be closed with a reply of your own, the check did not read that reply. After "no, leave them alone" an earlier yes could still pass as your answer.
> - **Now** such a reply counts as your latest message, like a typed one. A no in it keeps the line, and a yes in it counts.
> - **When in doubt the line stays:** answers you had picked before writing the reply can stop a change, not allow one. Claude does not see them either.
> - **The evidence.** <the numbers of the counted run>
> - **Not covered.** Not tried with a real model. A note you add to a single answer is not read.

Script checks: `dev/test_si.py` has 2 more.

## docs/limits.md, the line on ask mode

"A free reply in place of the answers is not read." becomes:

> A reply that closes the whole dialog counts as your latest message (since <version>, experiment <number>); what was picked beside it can stop a change and not allow one. A dialog of more than 20,000 bytes counts as a no. A note added to a single answer is not read.

## dev/IMPROVEMENTS.md, row 6

In place of "a free reply in place of the answers is not read":

> a reply that closes the dialog is read in <version> (experiment <number>). Left: a note added to a single answer (`annotations` in the record) is not read

## README.md

Nothing.
