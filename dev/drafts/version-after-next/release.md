# Draft of the changelog for 0.2.138, and what else the release changes

Written on 2026-12-26, before the last checks. **323 has not passed:** its count broke off on the Mac before a skill was tried there (`ff7933d9` on `koen/project-thread-nz2rha`), and the owner has been asked what runs again. Its section below keeps `<...>` until a count has passed; if none does, the section, its line in the list and its lines in `docs/limits.md` and `docs/reference.md` go again. The numbers of script checks are those of run 51883100110 on `af2d719b`, with 323 in it. Look at them once more in the run on the release commit.

## 0.2.138
Nine changes and one small repair. Two of them close faults that could do harm without a word: a new skill's trial that wrote into your real project, and a secret check that a commented-out line switched off.

- New skills are tried only where a sandbox protects your project: on a Mac, and on Linux with `bwrap`. On Windows they are kept untried.
- Two gaps in the check for secrets are closed.
- Your notes are no longer lost or changed in six cases.
- A note that is no longer true goes when Claude replaces it right after a save.
- A password you take out of a note by hand is gone from the plugin's track record too.
- A skill made from a request you repeat is refused less often.
- On Claude Haiku, more of what you say in passing is kept.
- The search on the notes page finds a note by its words in any order.
- On Windows with Git Bash the plugin no longer waits five minutes for a program it stopped.
- On Windows without Git Bash, ask mode sees more commands that would delete your notes.

### The steps of a new skill are tried only where a sandbox holds them
- **What was wrong.** Since 0.2.132 the steps of a new skill are run once in a copy of your project. In a project with a linked git worktree inside it, such as `.claude/worktrees/x`, a commit tried in the copy landed on your **real** branch, and nothing said so. A link that git brings back, or a script that reads the project's whole path, could do the same. Seen on Linux without `bwrap` and on Windows. On a Mac the sandbox stopped the steps; only some git settings could be written, where `.git` or its `config` is a link.
- **Now** no step is run where there is no working sandbox: on Windows, and on Linux without `bwrap`. The skill is kept and says that its steps were not tried. On a Mac, and on Linux with `bwrap`, steps are tried as before, and the script's own git runs in the sandbox too.
- **What you lose.** On Windows, and on Linux without `bwrap`, a new skill with a broken step is no longer caught, as before 0.2.132. The owner of the plugin chose this over try-outs that could reach your project.
- **Was your project touched?** Only what a skill's own steps do can be there, such as a commit. `git log` in each worktree and submodule shows commits; `git status` shows changed files.
- **The evidence.** Experiment 323, by script on GitHub's machines: `<0>` of `<240>` trials changed the real project, `<n>` of `<240>` before. With a sandbox at least `<18>` of 20 broken skills were caught each time and `<0>` good ones refused. Two earlier repairs that still ran steps without a sandbox were broken by hand and dropped.
- **Not covered.** A sandbox does not keep a step from reading. A `bwrap` that hangs holds the trial up for about 40 seconds. No real project and no work laptop was tested.

### Two gaps in the check for secrets are closed, and faults from the audit
- **What was wrong.** A line `# secret_guard: off`, commented out, switched the check off, and so did an `off` that a later line takes back. And a password with a backslash and an n, r or t typed in it could be saved.
- **Now** neither happens. If you wrote `OFF` or put a blank before the colon, write `secret_guard: off`, or the check is on again.
- **The evidence.** Experiment 319, by script on Windows, macOS and Linux: 180 of 180 made-up passwords with such a pair were refused, 125 before, and 0 of 720 harmless lines newly refused. The largest delay was 4.4 ms for a request, on one of three Macs; 5 are allowed.
- **Not covered.** Such a password in a note that a shell command writes, one whose pair is followed by another backslash or stands right behind "=" or ":". A long text full of such pairs takes seconds to check, and the plugin's own saves can refuse it as too long.
- **From the audit of every source and test file:** a repeated request is remembered although a skill's description holds its verb inside another word ("ship" in "relationship"); a repo that switches Claude Code's own memory back on is no longer reported as off; `repo-on` says when a folder above still keeps saving off; the import names the right file when Codex or Copilot keep theirs elsewhere; look back keeps Windows paths as they were typed; `--speed` is right on a Mac; without Git Bash the notes page shows the topics in `self-improve/notes` and reads `- cap: 40`. With `company_update: on` a subagent gets the same caution about the team's notes as the session; whether it heeds that was not tried.

### Notes are no longer lost in six cases
- **What was wrong, and is repaired:** (1) your own lines in a notes file went when its last note was removed or undone; (2) your own lines went when a topic in two places was joined; (3) with sync on, a notes file that lost its first line was removed on your other computers; (4) a file that could not be read was replaced; (5) a notes file that is a link became an ordinary file; (6) files behind a very long change to the team's notes were not named.
- **The evidence.** Experiment 328, by script, counted on these six repairs alone: no line was lost in 330 random series with 10,928 commands, on Linux, macOS, and Windows with and without Git Bash. The version without them lost something in every series in bash. The sixth was checked by one script check on each system. An older check asserted that a file with your own words goes away with its last note; it was changed.
- **In PowerShell the count shows little of the gain.** There the version without the repairs lost something in only 1 to 6 of 10 series. So it shows that the repairs do no harm there, and only in a few cases that they help.
- **Not in this version:** a repo note that is taught in a worktree under `.claude/worktrees/` still goes away with that worktree, and from there ask mode still lets a shell command delete the main folder's repo notes. A first count had a repair for that inside and passed. It was held back, because it would have hidden a repo's `AGENTS.md` in worktrees, and the six others were counted again without it, with other numbers.

### A note that is no longer true goes when Claude replaces it right after a save
- **What was wrong.** The plugin asked for that second command and then answered "Already saved, nothing written", so the old line stayed beside the new one.
- **The evidence.** Experiment 331, by script on Ubuntu, macOS and Windows with and without Git Bash: the old line went in 720 of 720 cases, in 0 of 720 before; in 720 other cases nothing changed. In ask mode a line you told still needs your yes.
- **What it is worth is shown by script only.** In 24 scripted sessions with Haiku 5.5, Sonnet 5.6 and Opus 5.6 none replaced a line right after a save, so none needed the repair.
- **When you say a rule again in other words,** Claude mostly gets it right without help: in 23 of those 24 sessions one line was left for the rule, and in 23 of 24 nothing was lost. Haiku missed one of each: it wrote a second line under another topic, and it did not save a new rule because the hook took the message for a repeated workflow. The plugin's wording for this stays as it is.
- **Not tested:** ask mode, real sessions, and a rule said again for the fifth time.

### A password you take out of a note by hand is gone from the track record
- **Now** it goes when the turn ends, also when you delete or rename the whole file, put an older copy back, or another session is saving at that moment.
- **The evidence.** Experiment 313, by script on Ubuntu 26.04, macOS 15 and Windows Server 2025: 0 of 1,530 made-up values stayed, 1,035 with 0.2.136. In PowerShell the end of a turn takes 20 to 29 ms less than in 0.2.136. A first attempt left nothing behind either, but was too slow in PowerShell 7 and was not released (experiment 306).
- **Not covered.** A file overwritten in place by an older copy that keeps its old date; `history.md` and `log.md`, which the check's scan names; real editors and real Windows laptops.

### A skill made from a request you repeat is refused less often
- **What was wrong.** The trial compares a new skill's commands with what the session ran, and Claude's co-author lines in a commit were enough to refuse a right skill.
- **Now** it knows the session's own commit again.
- **The evidence.** Experiment 317: 11 of 12 scripted sessions made a skill, Haiku 5 of 6 and Sonnet 6 of 6; in the count before, without the repair and on another routine, it was 3 of 12 with the same two models. A first count had failed on skills written by sessions that did not know the rules (experiment 314).
- **The number looks better than the repair is.** In half of the sessions the commit was left untried, because the script takes the word "open" in its message for a program; in three sessions the repair made the difference. That stays so: a commit whose message holds such a word is not tried, and the skill says so. Three repairs for it were built and none was safe (experiment 318, withdrawn before its count).

### On a small model: more of what you say beside a task is kept
- **What was wrong.** Say something for good beside a task, without a word like "always" ("write the migration. running it is my job"), and the plugin's hook often did not notice. Claude Haiku then lost about one in three of such instructions.
- **Now** the hook asks about every task with a second sentence, unless a word ties it to this one task ("this time", "for now", "today"). It also says that what the task itself changes in the repo is nothing to save.
- **The evidence.** Experiment 312, 48 scripted sessions on Haiku 5.5, in auto mode: of 96 instructions that 0.2.136 does not notice, 86 were kept instead of 66. Something was saved from 1 of 96 messages with nothing to keep, instead of 0.
- **What stays.** About one in five wishes about how to work with you is still lost (10 of 48). Other models get exactly what they got before. Ask mode, real use and other small models were not counted.

### The search on the notes page finds a note by its words in any order
- **Now** it also finds a note when its words are typed in another order, apart from each other, or with another ending: "friday deploys" finds "No deploys to production on Fridays". What found something before finds the same.
- **The evidence.** Counted by a script, not with people: with two or three remembered words 105 of 110 notes come on the screen, 15 before (experiment 340).
- **What stays.** Every word has to be in the note. The first count had failed on one of eight conditions: a search with one word in two forms, "repo repos", showed 49 of 360 notes (experiment 330). The second was made with other notes and without such searches, so this is still so. Only Chromium was tried.

### On Windows with Git Bash: no more waiting for five minutes
- **What was wrong.** When the plugin stopped a program that took too long, such as one in a sync or in the update of the team's notes, it could wait about five minutes for a half-started one that was left. It was found in the trial of a new skill, which no longer runs on Windows.
- **Now** the half-started program is found and ended, and nothing that the plugin did not start.
- **The evidence.** Experiment 327, by script on GitHub's Windows machines: in trials of a skill that ran out of time 28 of 300 waited before and 0 of 300 now; in a later look with old and new side by side 22 of 120 old stops were followed by the wait, and 0 of 120 new ones; in the sync and the team's notes 0 of 120 stops took over 30 seconds now, and the version before was not counted there. None of the programs beside it was ended in 400 stops.
- **The price.** Stopping a job on Windows takes about 0.1 seconds longer, and about twice as long when very many programs are starting at the same time.
- **Not explained.** On one of four busy machines 31 of 100 stops took over 30 seconds. In two later looks 1 of 300 and 0 of 120 did. Whether a real sync ever waited five minutes is not known.

### Without Git Bash, ask mode sees commands that run inside the notes' folder
- **What was wrong.** When the session's shell stood in `~/.claude`, `rm rules/gateway.md` went through in ask mode without your yes.
- **Now** it is refused, as it was in Git Bash. This is a repair without an experiment of its own: one line, with a script check that fails without it, in PowerShell 5.1 and 7.

### Checks, and what was not tried
- Script checks: 1543 with bash 3.2; 1552 with a newer bash.
- **One line that no experiment counted:** the notes page's skill now tells Claude that the search takes words in any order.
- **Each change was counted by itself, not all of them together.** The script checks ran on the whole. 312, 313 and 317 were counted on a base that still held two changes that did not make it into 0.2.137 (295 and 299).
- **Not in this version:** a faster check for texts full of quotes (experiments 308 and 322 failed), keys behind other words in a path (320 failed), and the nearest notes when a search finds nothing (341, which passed and comes later).
- **Known, and as before:** with `CLAUDE_CONFIG_DIR` set, notes and skills are saved where Claude Code does not look; after a repo note an `AGENTS.md` can be missing in a subfolder or a worktree. [Limits](docs/limits.md)
- **Not tried:** a real model with most of this version (only 312, 317 and 331 had scripted sessions with one), a real Copilot chat, Windows 10 and 11, and a computer whose administrator limits PowerShell.

---

## What else the release commit changes

- **Done on this branch already:** `docs/limits.md` and `docs/reference.md` for the whole version. They say 0.2.138, so they go to `main` only with the release.
- **`plugin/skills/notes-page/SKILL.md`**, "What the user can do on the page": the line on the search box is on this branch already. It is the only text under `plugin/` beside the version that was in no counted patch, and the release commit names it.
- **`dev/IMPROVEMENTS.md`:** rows 70 (text in `../by-hand-2/README.md`), 76, 81 (the plugin's part, see `../slop-bugs/texts.md`), 83, 86, 89 to 93, 101: done with 0.2.138. Row 82: proposed to close with 323, see `../out-of-the-copy/texts.md`. Row 85: nothing is copied on Windows any more; its harm is gone with 323. Row 99: done, both parts passed and were judged twice. Rows 74, 75, 79, 80, 87, 88, 94, 95 to 97, 102 and 103 stay open.
- **`evals/data/results.json`:** the entries of 319 (`../slop-bugs/texts.md`) and 323 (`../out-of-the-copy/texts.md`), and those of 306, 313, 327, 328, 330, 331 and 340, as far as they are not in it. Then `evals/build.py` and the README's pictures, where matplotlib and fonttools are there.
- **`dev/SCOREBOARD.md`:** 312 "Released in 0.2.138"; 340: 105 of 110 with 236 notes, beside it 330's 157 of 167 with 360 notes, which failed.
- **`dev/HANDOFF.md`, `dev/ROADMAP.md`, `evals/analysis/README.md`:** the lines that say "a later version" about 312, 313, 317, 319, 327, 328, 331 and 340.
- **Drafts** of the released experiments move to `evals/analysis/experiments/` with their records.
