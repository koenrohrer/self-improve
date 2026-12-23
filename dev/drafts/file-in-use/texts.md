# Texts for the release

## Changelog

> ### Windows without Git Bash: a save no longer fails because another session is saving
> - **What was wrong.** When several sessions saved at the same moment, one could answer "Nothing changed: ... The process cannot access the file". In rare cases a note was even reported as saved and was not there, because two sessions wrote at once.
> - **Now** a save waits for up to about two seconds until the file is free. If it does not get free, the answer says whether something was written. Only one session writes at a time, and the others stand in a queue, so none is left out.
> - **Ask mode** no longer lets a change through unchecked when your settings file is in use at that moment.
> - **The evidence.** The first form failed its count (experiment 259: 2 of 3,600 saves refused, none lost) and was held back. This one: <number>, <numbers of the counted run>.
> - **Not covered.** A file that another program holds for longer. With Git Bash sessions do not get in each other's way, but a save does not wait for other programs.
> - **What you can do.** If a note you remember is missing on such a computer, tell Claude again.

## docs/limits.md

At the end of the line on Windows without Git Bash. The sentence there now ("A file in use (since 0.2.133)") says that this change is in 0.2.133; it is not, so it has to go from that version. For the version with this change, instead:

> **A file in use (since <version>):** when several sessions save at the same moment, they stand in a queue, each for up to 15 seconds. When another program has a notes file open, a save waits for up to about two seconds. If the file is still not free, the answer says whether something was written. Before, the save failed at once, and in rare cases two sessions wrote at the same time and one note was lost although it was reported as saved. With Git Bash there is no queue and no waiting for another program: the save is refused, and if only the history or the log is in use, the note is saved without a word that undo or the log does not know it.

## README.md, dev/IMPROVEMENTS.md

Nothing for the README. For the list, if wanted: with Git Bash, "Saved" does not say when the history or the log could not be written.
