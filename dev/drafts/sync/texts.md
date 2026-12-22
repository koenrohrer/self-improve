# Texts for the release

Numbers in capitals come from the counted run.

## CHANGELOG.md

**The same notes on your other computers.** Off unless you ask for it.

- **What was.** Notes stayed on the computer where you said them. On a second one you started from nothing.
- **Now** you can say "sync my notes through ~/notes-sync". Name a folder that all your computers have: a clone of a private git repo of yours, or a folder that iCloud Drive or OneDrive keeps in step. New, changed and removed notes then reach the others by themselves, in the background, after a save and when a session starts.
- **If you changed the same note on two computers,** both versions stay and you are told. The plugin never picks one.
- **What stays at home:** settings, the log, the history, the track record of your notes, notes for one repo only, and every line that looks like a secret. If the secret check does not answer, nothing leaves. A git repo that anyone can read is refused, also when it becomes public later, and so is the folder of your team's shared notes.
- **Repaired on the way:** a topic file that is not loaded and holds only words you typed yourself is no longer deleted.
- **The evidence.** Experiment NNN on Windows Server 2025, Ubuntu 26.04, macOS 15 and the owner's Mac, three seeds each: SERIES random series of changes on three made-up computers ended the same on all of them, no line was lost, and all CONFLICTS conflicts were named. None of SECRETS made-up secrets reached the shared folder.
- **Not covered.** A real iCloud Drive or OneDrive, a real GitHub repo and a session with Claude were not run. What arrives is loaded from the session after. On Windows it needs Git for Windows; without it the command says so and does nothing.

## docs/limits.md, new line after "Several sessions saving in the same instant"

`- **Sync between computers (0.2.N, experiment NNN).** Off by default. Notes that arrive are loaded from the session after. Only dated notes are shared: a line you typed without a date stays where it is, and so does a topic file whose name has capitals or blanks. A note that another computer removed is not in this computer's undo. The track record is each computer's own: a note corrected on another one keeps the counts it has here, and the correction is counted there. Without Git Bash on Windows there is no sync. The shared folder keeps the marks of removed notes for good, and git keeps their old text in its history. Commits of your own that wait in that clone are pushed along. Whoever can write to the folder can change your notes. A note stays where it is when it is longer than 4,000 characters, holds signs that cannot be seen or an `@` in front of a path. A clone, or a repo on this computer behind it, with settings of its own that could name a command is refused, and hooks of such a repo are not run. More than 3,000 notes, 500 on one topic or 1 MB in the folder are taken for a fault and not read. Whether a repo is public can only be asked over https: when the plugin cannot find out, as for an ssh address of any server but GitHub, GitLab and Bitbucket, it asks you before it switches sync on. The secret check finds the kinds it knows; another secret leaves with its note. Not tried: a real iCloud Drive, OneDrive, GitHub repo or ssh server, and whether Claude passes a conflict on as it is told to.`

In the line "Windows without Git Bash", behind "importing notes,": `sync between computers,`

## docs/reference.md

List of what you can say, new line after the one on `/self-improve:share-notes`:
`- "sync my notes through ~/notes-sync" keeps the same notes on more than one computer (since 0.2.N). Say it on each of them, with that computer's path to the folder. "How does sync stand?" shows the state and open conflicts, "stop syncing" ends it on this computer and leaves the notes.`

Settings, new row after `codex_notes`, `copilot_notes`:
`| `sync_folder` | `off` | Since 0.2.N: a folder through which your notes are kept in step with your other computers, a clone of a private git repo or a folder that a sync service keeps. Changed by saying so, not by editing the line. It runs in the background after a save and at a session start, for git at most 30 seconds per call, and never on an ordinary request. A note changed on two computers is kept in both versions and shown until one goes or you say that both are right. |`

Files, new row after `~/.claude/self-improve/repos.list`:
`| `~/.claude/self-improve/sync/` | Only with sync on: what was last seen of the shared notes, and a random id for this computer. In the shared folder each computer writes one file, `self-improve-sync/<id>.txt`, with the notes and no name of yours or of the computer. |`

## README.md

No change. It is off by default, and a row in the table would take the page over 900 words.

## dev/IMPROVEMENTS.md, row 9, last column

Old: `| open |`
New: `| **done** in 0.2.N (experiment NNN): SERIES random series on three made-up computers, no line lost, every conflict named. Real sync services and sessions are not tried |`

`dev/COVERAGE.md`, row `settings`: name the new key `sync_folder`, not run in sessions. `dev/README.md`: `dev/test_sync.py`, if the test files are listed there.
