# Texts for the release

## Changelog

> ### When the plugin asks before saving: in a dialog with several questions, each answer belongs to its question
> - **What was wrong.** Claude Code can ask several questions at once. A yes to one of them could pass for a yes to replacing a line you told, and a no to one stopped a yes to another.
> - **Now** only the answer to the question about that line counts as your yes. A no to another saved note that is quoted in its question no longer stops it.
> - **When in doubt, a no still counts:** if it cannot be told what a no was about, the line stays and Claude asks again, about this line alone.
> - **The evidence.** <the numbers of the counted run>
> - **Not covered.** Not tried with a real model. If you close the questions with a reply of your own, that reply is not read by the check.

Script checks: `dev/test_si.py` has 3 more; with item 53 too 1278 with bash 3.2 and 1286 with a newer bash.

## docs/limits.md, the line on ask mode

Its last sentence ("With several questions in one dialog the script reads all answers, but not which question each belongs to: ... (experiment 242).") becomes:

> With several questions in one dialog, the yes has to stand at the question that names the line best (since <version>, experiment <number>). A no to another question stops the change too, unless that question quotes another saved note in full and the line's own question quotes the line. If no question names the line, a yes to any of them may pass for it. A free reply in place of the answers is not read.

## dev/IMPROVEMENTS.md, row 6, in place of "Later: ..."

> each answer of a dialog tied to its question in <version> (experiment <number>). Left: a no still stops a yes when its question does not quote another saved note; a free reply in place of the answers is not read

## README.md

Nothing.
