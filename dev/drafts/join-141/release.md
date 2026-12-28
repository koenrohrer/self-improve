# Draft of the changelog for 0.2.141, and what else the release changes

Written on 2026-12-28. 373 and 376 have passed, each with its plan on `main` before its count.

## 0.2.141
On Windows without Git Bash, a save that was stopped halfway could lose a whole notes file. This version repairs that.

- On Windows without Git Bash a save that is stopped while it writes leaves the old notes file or the new one.
- A note that goes on in the next line keeps that line when two notes folders are joined, when you undo, and in the copies for Codex and Copilot. On Windows without Git Bash this stays as it was.
- The notes page, the plugin's description and the guides now say "your agent" where they said "Claude".
- A very long shell command no longer outlasts the check for secrets.
- A note can no longer be saved under the name of the plugin's own list, where it was lost.

### On Windows, a save that is stopped no longer loses a notes file
- **Whom it concerns.** Only Windows without Git Bash.
- **What was wrong.** For a short moment of each save the notes file was gone. When the window was closed or the program ended just then, it stayed gone, and the next save began a new file with only the new line, without a word.
- **Now** the new file takes the place of the old one in one step.
- **What to do** if a notes file went missing with an older version: its text is probably still in the same folder, in a file with `~RF` and a number in its name. `docs/limits.md` says how to get it back.
- **The evidence.** Experiment 376, by script on GitHub's Windows machines with PowerShell 5.1 and 7: 0 files lost in 1,821 saves and other writes that were stopped on purpose, 56 in 2,599 before. These stops were aimed at that moment, so the numbers don't say how often it happened by itself. A save takes at most 1.08 times as long.
- **What stays.** When another program keeps the notes file open for more than 2 seconds, it is still written the old way, and that save takes about 3 seconds instead of 1. A stopped save can leave a file that ends in `.self-improve.tmp` beside your notes until the next save. In a repo git shows it as a new file, and it holds your private notes, so don't commit it.
- **Not tested:** a user's own Windows computer, OneDrive, a network drive, and a loss of power.

### A note's second line is no longer lost
- **Whom it concerns.** Notes files that were edited by hand or wrapped by a formatter. The plugin writes every note on one line.
- **What was wrong.** When a topic lay in both notes folders, joining them could lose a note's second line or put it behind another note, which changed what that one says. `undo` of a saved note left a second line that you had added. The copies for Codex and Copilot, and those from an old notes folder, held the first line only.
- **Now** each of these treats the note as a whole. If you changed a saved note by hand since, `undo` leaves it alone and says so. When you say the first line of such a note again, the reply shows all of it.
- **The evidence.** Experiment 373, by script on Linux, macOS and Windows with Git Bash, 24 rounds for each of two seeds: right in every round. Before, two folders were joined wrongly in 23 of 24 rounds.
- **What stays.** Without Git Bash it is as before. A line that is not indented, or stands behind a blank line, still counts as your own text. The sync between computers and the search for related notes still look at single lines. What an older version lost does not come back.
- **Not tested:** Codex and Copilot themselves.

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
- **The whole version.** 373 and 376 were each counted by themselves. The test of 376 then ran once more on the whole version and passed, and so did every script check on Linux, macOS and Windows.
- **Not in this version:** finishing an undo that was stopped halfway. Its second and last try (experiment 371) did not pass its test either, so it stays a known limit.
- **Not tested:** a real session with a model on this version, and a real Codex or Copilot.

## What else the release commit changes

- **Done on this branch already:** the records of 373 and 376 in `evals/analysis/experiments/300-399/`, `evals/data/results.json`, `topics.json`, the experiments page and its index, `dev/GOLDEN.md` (but the version in its heading), `dev/ROADMAP.md`, `evals/analysis/README.md`, the rows 118, 130, 131, 133, 134, 136, 138 and 139 of `dev/IMPROVEMENTS.md`, what `dev/HANDOFF.md` says of 373 and 376, `docs/limits.md`, and the count on the front page and in `evals/README.md`: **341 experiments, 153 changed the plugin, 188 changed nothing.** Those texts name the version 0.2.141.
- **Left for the release commit:** the version (`dev/release.py bump`, `plugin_version`, the heading in `dev/GOLDEN.md`), this entry with its two numbers of checks (on `17683649` 1645 on macOS with bash 3.2, 1654 on Linux) and its date, `dev/HANDOFF.md` ("Last updated", "Released:"), and the pictures by `evals/build.py` and `dev/readme_art.py`.
- **Under `plugin/`, in no counted patch,** named in the entry: rows 130, 131 and 136.
- **Not in it:** `de7e795a`, the welcome line and one refusal in the words "your agent". It is reverted and waits for a test with a real model.
