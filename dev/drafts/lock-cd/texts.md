# Texts for the release

## Changelog

> ### When the plugin asks before saving: a save from a folder with an accent in its name goes through
> - **What was wrong.** If Claude was in a folder like `/srv/café` and saved a note that mentions a command such as `rm`, the save could be refused, although a note is only text. On Windows without Git Bash this happened in any folder Claude changed to first.
> - **Now** such a save goes through, whatever letters the folder has. Commands that would remove a line you told are refused as before.
> - **The evidence.** <the numbers of the counted run>
> - **Not covered.** On Windows with Git Bash, a save through the PowerShell tool can still be refused in such a folder. Not tried with a real model.

Script checks: `dev/test_si.py` has 2 more.

## docs/limits.md

Nothing to take out: the fault is not named there. To add, at the end of the line on ask mode:

> A file name directly before a closing backtick is not seen either.

## dev/IMPROVEMENTS.md, row 53, state

> **done** in <version> (experiment <number>): of <n> harmless saves refused <before> before, 0 now; no losing command passes that was refused before

## README.md

Nothing.
