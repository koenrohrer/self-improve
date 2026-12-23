# Texts for the release

## CHANGELOG.md

One line in the list: `- Security fix for Windows: two gaps, one in the sync between computers and one in the secret check.`

### Security fix for Windows: two gaps, one in the sync and one in the secret check
- **Sync between computers.** New versions of Git Bash call their system by another name, and the sync did not know it. If the shared folder was a git clone whose remote was written as a drive without a slash (`C:notes.git`), the sync took that folder for a server. Your notes were not synced until you said that the repo is private. After that yes, a command named in that repo's settings could run on your computer. Now such a remote is checked like any other folder.
- **The secret check.** In a session that runs in the folder `~/.claude`, a PowerShell command could write a password into a note by a short path such as `rules\a.md`. Claude Code never handed that command to the check. Now it does.
- **What it costs.** Nothing for an ordinary PowerShell command. One that contains `rules`, `skills`, `self-improve` or `memory` takes up to WORD_MS ms longer; one that names `.claude` got faster (NAME_R ms, now NAME_V), because the check now starts once for it and no longer three times.
- **The evidence.** Experiment NNN, in Claude Code 2.1.356 on Windows Server 2025 with a stand-in for the model.
- **Not covered.** A session that runs in the `rules` folder itself: a PowerShell command there that names none of the folders is still not checked.

## docs/limits.md

1. In the texts of guard-gaps (their number 4) one sentence changes. Old:
   `So does, in Claude Code on Windows, a PowerShell command that runs in the folder and never names it.`
   New:
   `So does a PowerShell command in Claude Code that runs in the rules or skills folder itself and names none of the notes' folders: looking at every PowerShell command would cost 80 to 190 ms each on Windows without Git Bash.`
2. The "Not covered" part of the guard-gaps changelog needs no change.

## docs/reference.md, README.md

No change.

## dev/IMPROVEMENTS.md, "How well it works"

`| NN | Two gaps on Windows | sync does not know Git Bash's new name for its system: a remote written C:folder is taken for a server, and after the user's yes a command in its settings runs; a PowerShell command that runs in .claude and writes by a short path is not checked | all eight ways to write a folder's address treated alike; five of five such writes stopped; an ordinary PowerShell command no slower | **done** in 0.2.N (experiment NNN). Open: a PowerShell command in a session that runs in the rules folder itself |`
