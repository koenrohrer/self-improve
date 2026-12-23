# Texts for the release

## Changelog

> ### Windows without Git Bash: a save no longer fails because another session is saving
> - **What was wrong.** When several sessions saved at the same moment, one could answer "Nothing changed: ... The process cannot access the file". In rare cases a note was even reported as saved and was not there, because two sessions wrote at once.
> - **Now** a save waits for up to about two seconds until the file is free. If it does not get free, the answer says whether something was written. And only one session writes at a time.
> - **Ask mode** no longer lets a change through unchecked when your settings file is in use at that moment.
> - **The evidence.** Experiment NNN: <numbers of the counted run>.
> - **Not covered.** A file that another program holds for longer. With Git Bash sessions do not get in each other's way, but a save does not wait for other programs.
> - **What you can do.** If a note you remember is missing on such a computer, tell Claude again.

## docs/limits.md

Is on the branch, at the end of the line on Windows without Git Bash.

## README.md, dev/IMPROVEMENTS.md

Nothing for the README. For the list, if wanted: with Git Bash, "Saved" does not say when the history or the log could not be written.
