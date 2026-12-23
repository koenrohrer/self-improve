# Texts for the release

## CHANGELOG.md

**On Windows, stopping something that takes too long no longer ends programs that are not the plugin's.**

- **What was.** When the team's or the sync's remote does not answer for 30 seconds, or a step of a new skill runs for more than a minute, the plugin stops it. On Windows with Git Bash that could also end other programs, even a Claude Code session or a service of Windows: Git Bash passes the stop on to every program with a matching parent number, and Windows gives those numbers out again. In every version with these parts so far.
- **Who it could reach.** Only Windows with Git Bash, and only with the team update or the sync switched on, or while a new skill was tried. On GitHub's Windows machines a stop ended one of 150 uninvolved programs about once in 26 stops (116 in 3,000). That was measured with many stops in a row; how often it happens on an ordinary computer is not known.
- **Now** the plugin ends only its own job there: in STOPS stops ENDED of BYSTANDERS uninvolved programs ended (experiment 261). Stopping takes up to about two seconds longer.
- macOS, Linux and Windows without Git Bash were never affected.

## docs/limits.md, new line after "- On Windows the helper script keeps its files under"

`- **Stopping what takes too long, on Windows (since 0.2.N, experiment 261).** Until 0.2.132 it could end programs that are not the plugin's. Now PowerShell ends only the job and the programs that began after their parent. Where PowerShell does not run, git itself is stopped, but its helper for the network can go on until the connection ends. Tried on GitHub's Windows machines, not on a user's own.`

## dev/IMPROVEMENTS.md, new row (next free number; 46 on da5403a6), under "Trust and safety"

`| 46 | On Windows the plugin ends no program that is not its own | stopping a fetch that never answers ended 116 of 450 uninvolved programs in 3,000 stops, also services of Windows, and now and then the check itself without a word | none ended in 3,000 stops, the job always ended, a check that fails without the repair | **done** in 0.2.N (experiment 261) |`

README.md and docs/reference.md: nothing.
