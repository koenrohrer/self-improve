# Texts for the release, used only if every condition of the plan holds

## docs/limits.md, a line of its own below "In ask mode a line you told ..."

- **In ask mode the lock reads a command, not the scripts it starts (experiment 279).** Only the plugin's own hook may note that you said yes. A command that calls that hook, or writes to its record, is refused. A command that does nothing but write texts into new files, in the folder the session runs in or in the one for temporary files, may name the hook (since 0.2.135; before, that was refused too, although it did no harm). Still refused when the text names the hook: writing over a file, a file anywhere else, a path with ".." or into a folder whose name begins with a dot, a second cd, and all of it in a session that runs in the home folder itself or with CLAUDE_CONFIG_DIR set. Such a new file can still be one that another tool runs later, as a Makefile. A script that was written earlier and calls the hook is not looked into when it runs. That was so before 0.2.135 as well.

## CHANGELOG.md, fixed

- In ask mode a command that only writes texts into new files of the project is no longer refused because the text names the plugin's prompt hook. One that runs something as well is refused as before. A script written earlier and run later is not checked, as before (experiment 279).

## dev/IMPROVEMENTS.md

The row on false alarms of this check: done in 0.2.135 (experiment 279). The owner agreed on 2026-12-24 to release it with the limit above.
