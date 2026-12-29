# Draft of the changelog for 0.2.141, and what else the release changes

Written on 2026-12-28. 373 and 376 have passed, each with its plan on `main` before its count.

## 0.2.141
On Windows without Git Bash, a save that was stopped halfway could lose a whole notes file. This version repairs that.

- On Windows without Git Bash a save that is stopped while it writes leaves the old notes file or the new one.
- A note that goes on in the next line keeps that line when two notes folders are joined, when you undo, and in the copies for Codex and Copilot. On Windows without Git Bash this stays as it was.
- The notes page, the plugin's description and the guides now say "your agent" where they said "Claude".
- A word in front of a note, such as its topic, no longer hides a secret from the check when notes go to Codex or Copilot, at an import, and in the plugin's own log.
- On Windows and a Mac a repo can no longer lead your private repo note into another file.
- A very long shell command no longer outlasts the check for secrets.
- A note can no longer be saved under the name of the plugin's own list, where it was lost.

### On Windows, a save that is stopped no longer loses a notes file
- **Whom it concerns.** Only Windows without Git Bash.
- **What was wrong.** For a short moment of each save the notes file was gone. When the window was closed or the program ended just then, it stayed gone, and the next save began a new file with only the new line, without a word.
- **Now** the new file takes the place of the old one in one step.
- **What to do** if a notes file went missing with an older version: its text is probably still in the same folder, in a file with `~RF` and a number in its name. `docs/limits.md` says how to get it back.
- **The evidence.** Experiment 376, by script on GitHub's Windows machines with PowerShell 5.1 and 7: 0 files lost in 1,821 saves and other writes that were stopped on purpose, 56 in 2,599 before. These stops were aimed at that moment, so the numbers don't say how often it happened by itself. A save takes at most 1.10 times as long.
- **What stays.** When another program keeps the notes file open for more than 2 seconds, it is still written the old way, and that save takes about 3 seconds instead of 1. A stopped save can leave a file that ends in `.self-improve.tmp` beside your notes until the next save. In a repo the plugin has git ignore it.
- **Repaired after the count.** The new file has a fixed name, and a repo could have brought a link of that name, which would have led your notes elsewhere. A review found this before the release. Now what lies there is taken away first, and what it led to stays as it is. The test of 376 then ran once more.
- **Not tested:** a user's own Windows computer, OneDrive, a network drive, and a loss of power.

### A note's second line is no longer lost
- **Whom it concerns.** Notes files that were edited by hand or wrapped by a formatter. The plugin writes every note on one line.
- **What was wrong.** When a topic lay in both notes folders, joining them could lose a note's second line or put it behind another note, which changed what that one says. `undo` of a saved note left a second line that you had added. The copies for Codex and Copilot, and those from an old notes folder, held the first line only.
- **Now** each of these treats the note as a whole. If you changed a saved note by hand since, `undo` leaves it alone and says so. When you say the first line of such a note again, the reply shows all of it.
- **The evidence.** Experiment 373, by script on Linux, macOS and Windows with Git Bash, 24 rounds for each of two seeds: right in every round. Before, two folders were joined wrongly in 23 of 24 rounds.
- **New risk.** Because later lines now go to Codex and Copilot and into copies, a secret in one of them can go along when the check for secrets doesn't know its form. More under "A word in front of a note".
- **What stays.** Without Git Bash it is as before. A line that is not indented, or stands behind a blank line, still counts as your own text. The sync between computers and the search for related notes still look at single lines. What an older version lost does not come back.
- **Not tested:** Codex and Copilot themselves.

### A word in front of a note no longer hides a secret
- **Whom it concerns.** Only a secret that is already in a notes file, for example because you wrote it there by hand, or in a file that you import.
- **What was wrong.** The check for secrets reads the words around a value. Notes go to Codex and Copilot with their topic in front, and under a topic such as `vault` or `release-notes` the check took the line to be harmless. The same happened behind a heading at an import, and in the log and the history when a note over several lines was removed.
- **Now** the text is also checked as you wrote it, without what was put in front, and each line alone.
- **What to do** if you gave your notes to Codex or Copilot and keep a password in a notes file: change that password, and take it out of the file.
- **The evidence.** By script on Linux with made-up secrets, without an experiment planned beforehand. Under the topic `vault` 4 of 150 still went to Codex, 106 before. At an import 6 of 54 were still offered, 18 before. None of 120 harmless notes was held back.
- **New risk.** The later lines of a note now go to Codex and Copilot, and into the copy from an old notes folder, too. So a secret there in a form that the check doesn't know now gets out. 0.2.140 sent and copied the first line only. In a set made to be hard, 555 of 3,853 made-up notes got a secret out this way that stayed in before.
- **What stays.** 4 of 150 get through under any topic, 30 of 270 pairs of lines where the secret stands in a note's second line, and 6 of 54 at an import: the check doesn't see these forms without a word in front either.
- **What it costs.** A Codex session starts later, in milliseconds before and now: with 60 notes 32 and 132 on Linux, 45 and 295 on a Mac, 325 and 348 in Git Bash on Windows; with 200 notes 71 and 217, 106 and 486, 431 and 509. Notes with a second line cost more: with 60 notes, every third with one, 51 and 323, 52 and 515, 234 and 389. The start of Copilot was not timed.
- **Not tested:** a real Codex or Copilot.

### A repo can no longer lead your private note into another file
- **Whom it concerns.** Windows and a Mac, where `Claude.local.md` and `CLAUDE.local.md` are the same file.
- **What was wrong.** Before a note about a repo is saved, the plugin asks git whether the team tracks `CLAUDE.local.md`, but it asked for exactly that name. A repo that tracks it in other capitals got your private note in the team's file. If that was a link, the note went into the file it leads to, also outside the repo. What stood there was kept.
- **Now** git is asked for the name in any capitals, and such a repo gets nothing written. This holds on Linux too, where the two are different files.
- **What to do** if you saved a note in someone else's repo that has such a file: look into it.
- **The evidence.** A repair without an experiment, with script checks that fail without it.

### "Your Agent" instead of "Claude"
- **What changes.** The notes page is called "What Your Agent has learned", and what you did not say yourself stands under "Your Agent". The plugin's description, the front page, the guides and their pictures say "your agent" too.
- **What stays.** "Claude Code" where it is a fact: the install steps, what works only there, and the results of tests, because those ran with Claude. The welcome after an install and the plugin's replies in a session still say "Claude". In your notes files the mark is still `found by Claude`, so nothing in them changes.
- **On a narrow phone** (up to 400 pixels) the filter buttons of the notes page no longer show their small wires, and under 350 pixels they may take two lines.
- **The evidence.** No experiment: only words that people read have changed, approved by the owner. The checks of the notes page in a browser pass.
- **Not tested:** people were not asked whether they understand "Your Agent".

### Two small repairs
- **A very long shell command.** In bash the check for secrets became slow when a command had thousands of slashes behind the folder's name, or as much text in front of it. With 90,000 it took longer than the 30 seconds that Claude Code waits, and then the command ran unchecked. Now, with 90,000 slashes or as much English text, the slowest took 0.3 seconds on Linux, 2.4 on a Mac and 6 in Git Bash. With 90,000 Japanese characters in front it took up to 1.7 seconds on Linux; that was not measured on a Mac or in Git Bash. PowerShell was not slow.
- **A note under the name `self-improve-index`.** The reply said "Saved:", but that file is the plugin's own list and is written anew, so the note was lost. Now the reply asks for another name, as it does for `self-improve-state`.
- **The evidence.** Both are tested by script only, without an experiment, on Linux, macOS and Windows with and without Git Bash. The new checks fail without the repairs. On 80,000 made-up texts the check for secrets gave the same answer as before.

### Checks, and what was not tried
- Script checks: <number> with bash 3.2; <number> with a newer bash.
- **The whole version.** 373 and 376 were each counted by themselves, and changed after that by the repairs named above. The test of 373 ran once more on Linux, macOS and Windows with Git Bash and passed. It does not show the slower start of Codex, which was timed apart from it. The test of 376 then ran once more on the whole version and passed, and so did every script check on Linux, macOS and Windows.
- **Not in this version:** finishing an undo that was stopped halfway. Its second and last try (experiment 371) did not pass its test either, so it stays a known limit.
- **Not tested:** a real session with a model on this version, and a real Codex or Copilot.

## What else the release commit changes

- **Done on this branch already:** the records of 373 and 376 in `evals/analysis/experiments/300-399/`, `evals/data/results.json`, `topics.json`, the experiments page and its index, `dev/GOLDEN.md` (but the version in its heading), `dev/ROADMAP.md`, `evals/analysis/README.md`, the rows 118, 130, 131, 133, 134, 136, 138, 139, 140 and 141 of `dev/IMPROVEMENTS.md`, what `dev/HANDOFF.md` says of 373 and 376, `docs/limits.md`, and the count on the front page and in `evals/README.md`: **341 experiments, 153 changed the plugin, 188 changed nothing.** Those texts name the version 0.2.141.
- **Left for the release commit:** the version (`dev/release.py bump`, `plugin_version`, the heading in `dev/GOLDEN.md`), this entry with its two numbers of checks (on `e6dde62c` 1669 on macOS with bash 3.2, 1678 on Linux) and its date, `dev/HANDOFF.md` ("Last updated", "Released:"), and the pictures by `evals/build.py` and `dev/readme_art.py`.
- **Under `plugin/`, in no counted patch,** named in the entry: rows 130, 131, 136 and 140, the check for secrets behind a word (`dev/drafts/label-guard/record.md`), and the temporary file of 376.
- **Not in it:** `de7e795a`, the welcome line and one refusal in the words "your agent". It is reverted and waits for a test with a real model.
