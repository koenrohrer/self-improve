# Draft of the changelog for 0.2.139, and what else the release changes

Written on 2026-12-26. 326, 341, 344, 345, 349, 350, 354, 355, 356 and 358 have passed; row 107 is a small repair without a count, and so is the one between 344 and 345. The repairs from the review of this version stand in the sections they belong to. 357 will not be in this version.

## 0.2.139
Trying a new skill could change settings of your computer for real. This version closes the known ways.

- The known ways in which trying a new skill could change your computer's settings, clipboard or services are closed.
- With `CLAUDE_CONFIG_DIR` set, notes, skills and the secret guard work in the folder Claude Code really uses.
- A repo note you teach in a worktree is kept in the main folder, when that has notes already.
- An `AGENTS.md` stays loaded beside an empty `CLAUDE.md`, or one with only front matter, when the first repo note is saved.
- The reply to a repo's first note says where the team's `AGENTS.md` is no longer loaded, and which setting brings it back.
- The search on the notes page shows the nearest notes when none has all of your words.
- The check for secrets takes about half the time on long text full of quotes.
- The secret guard stops more passwords in round brackets.
- Edits copied from the notes page are only applied when you send them yourself, not when they arrive from another session, a channel or inside any other tag.
- On Linux and macOS a save right after a one-shot session (`claude -p`) is hardly ever refused any more.
- The plugin's log no longer says that a new skill was tried when it was not.

### The known ways out of the sandbox for new skills are closed
- **What was wrong.** Since 0.2.132 the steps of a new skill are run once more in a sandbox. It held back files and the network, but not other programs that are already running and do the work when asked. So a step such as `defaults write` really changed the setting, with the value chosen for the try, and nothing said so. On a Mac this was seen with settings, the clipboard and the DNS servers, and through small programs also with the volume and opening an app. On Linux with `bwrap` it was seen with Docker and the user's services.
- **Now** the sandbox closes these ways itself, for compiled programs too. On a Mac a step can look up six services of the system and no others. On Linux the files through which programs are asked are empty inside the sandbox. Commands known for this, such as `defaults write`, `pbcopy`, `networksetup` and `gsettings`, are not run; the skill is kept and says so.
- **Was something changed on your computer?** Only what a new skill's own steps do can be there, since 0.2.132. `~/.claude/self-improve/log.md` names each new skill that was tried.
- **The evidence.** Experiment 350, by script on GitHub's macOS 15 and Ubuntu 24.04: 0 of 39 trials reached another program, 39 of 39 before. About 40 ordinary commands per system ran as before, 20 of 20 broken skills were caught each time, and no good one was refused. A trial takes 0.09 seconds longer on Linux and no longer on the Mac.
- **Nobody attacked this repair by hand.** Three earlier repairs of the trial were attacked that way, and each time it found something the script had missed. The owner chose to release this one on the scripted test alone. So the ways listed here are closed; that there is no other is not shown.
- **What you lose.** Some commands that were tried before are now left untried, and the skill says so: `mdls`, `xcrun simctl` and `security list-keychains` on a Mac, `loginctl`, `hostnamectl` and `timedatectl` on Linux. Where many programs open and close connections at once, the sandbox on Linux can fail to start; that left one of 40 skills with an untried step.
- **Not covered.** A step can still read what it finds and can stop other programs of yours. A right skill whose program needs another service of the system can be refused as broken. Settings of a Linux desktop were not tried. No real project and no work laptop was tested.

### With `CLAUDE_CONFIG_DIR` set, the plugin works in that folder
- **Whom it concerns.** Only those who set this variable, which gives Claude Code another folder than `~/.claude`.
- **What was wrong.** The plugin saved in `~/.claude` all the same. You read "Saved:", and the note never came back. The secret guard did not watch the real folder, so a key could be written there. Since 0.2.132 the note command in ask mode could also remove a line after your no.
- **Now** notes, skills, settings and the guard use the folder the variable names. Your settings are copied there once. Notes that an older version left in `~/.claude` stay there: the plugin asks whether to copy them, at most once a week until you answer, and copies nothing without your yes. On Windows without Git Bash it asks once.
- **What to do** if you had the variable set: look for keys in that folder yourself. The plugin does not search it for old ones.
- **The evidence.** Experiment 345, the second attempt, after 329: 100 of 100 script checks on Linux and macOS, 86 of 86 on Windows with Git Bash and 76 of 76 in each PowerShell; without the change 71 of the 100 fail. The real Claude Code 2.1.358, with a stand-in for the model, loaded the notes and skills in 24 of 24 runs on Linux and macOS. With the variable unset, an edit of a file in a folder named `rules`, `skills` or `self-improve`, or in a project's `memory` folder, takes a little longer: about 1 ms on Linux, 7 on macOS and 37 on Windows with Git Bash. That was not measured without Git Bash. Other edits take no longer.
- **A repair without a count of its own.** When this was joined with the change for `AGENTS.md` below, in a repo that lies in your home folder, a `CLAUDE.md` in `~/.claude` made the first repo note end the loading of the team's `AGENTS.md`, when the variable was set. It was repaired before the release. In the real Claude Code 2.1.358, on Windows with and without Git Bash, macOS and Linux, nothing is missing after a repo note that 0.2.138 keeps, and with the variable unset nothing is different (rules written down before, one run). Claude Code 2.1.300 still loads `~/.claude/CLAUDE.md` with the variable set; there `AGENTS.md` comes in addition from the first note on.
- **Three repairs from the review before the release,** without an experiment of their own, each with a script check that fails without it. An old skill with a key in it was copied to the new folder unchecked; now it stays where it is and you are told the file and the line. A folder whose name has no plain letter or digit, such as `工作`, was not guarded at all; now it is, but without Git Bash not when the name has a blank in it. With a folder called `work`, a command in `/workspace` could be refused; now only the whole name counts.
- **What stays.** Sync stops when you set the variable after you had switched it on: switch it on again with the variable set. With a folder called `work`, `config` or `code`, a text with a key in it is also refused in another folder of that name that holds `rules`, `skills` or `self-improve`. `docs/limits.md` says more.
- **Not tested:** a real Claude Code on Windows with the variable set.

### Repo notes from a worktree, and an empty `CLAUDE.md`
- **What was wrong.** A repo note taught in a worktree such as `.claude/worktrees/x` lay in a file that git ignores, and went away with the worktree. From there ask mode also let a shell command delete the main folder's repo notes. And in a repo with an `AGENTS.md` and an empty `CLAUDE.md`, the first repo note made Claude Code stop loading `AGENTS.md`, without a word.
- **Now** such a note goes into the main folder's `CLAUDE.local.md`, when that file has text in it. Ask mode refuses the command from the worktree too. A `CLAUDE.md` with only blanks, comments and front matter (the lines from `---` to `---` at its top) counts as none, so `AGENTS.md` stays loaded.
- **What stays.** The first repo note of a repo still goes with its worktree, and the reply says so: a new file in the main folder would end the loading of `AGENTS.md` elsewhere in the repo. So does a note in a worktree beside the repo. A worktree whose way to the main folder git wrote relative (`worktree.useRelativePaths`) counts like any other; that was repaired after the count. A `CLAUDE.local.md` made before this version is not changed.
- **The evidence.** Experiment 344, by script on Windows with and without Git Bash, macOS and Linux: no line was lost in 330 random series, and rules and notes were loaded as they should be in the real Claude Code 2.1.358 with a stand-in for the model. A sync takes as long as before (at most 1.02 times). It is the second attempt: the first (332) failed on that time, which was measured unevenly.
- **Front matter** is experiment 354: beside 69 forms of a `CLAUDE.md`, the team's `AGENTS.md` was lost in 20 after the first note before, and in none now, on the same systems. Still wrong, all named in `docs/limits.md`: beside a `CLAUDE.local.md` that holds only a comment or front matter, with a no-break space in such a file, and without Git Bash with a byte order mark before a comment or a home folder written in its short form.
- **Not tested:** an interactive session, whether Claude Code really removes a clean worktree at the end, and a user's own Windows computer.

### The reply says where `AGENTS.md` is no longer loaded
- **What was wrong.** Once a repo has a `CLAUDE.local.md`, Claude Code loads no `AGENTS.md` by itself. The plugin's line `@AGENTS.md` helps in the main folder only. In a session started in a subfolder, or in a worktree inside the repo, the team's rules were gone after the first repo note, and nothing said so.
- **Now** the reply to the first repo note says it, names the file, and names the setting that brings the rules back: `claude-md-and-agents-md` in `/config`, Project instructions. That setting holds for all of your repos. For a note taught in a worktree inside a repo whose main folder has a `CLAUDE.md`, the new file also gets its line `@AGENTS.md`.
- **What stays.** The rules are still not loaded there until you set it. A repo that has a notes file already gets no such sentence, and a few rare cases are not found; `docs/limits.md` names them.
- **The evidence.** Experiment 355, in the real Claude Code 2.1.358 with a stand-in for the model, on Windows with and without Git Bash, macOS and Linux, with 40 random repos for each of two seeds: the first note took an `AGENTS.md` from some session in 22 of 40. The reply was silent in 12 and 16 of these before and in none now, and it never spoke of a loss where there was none.
- **What it costs.** The first note of a repo takes longer, once. In a repo of 20,000 files that was 17 ms on Linux, up to 63 on macOS, up to 250 in PowerShell and up to 456 in Git Bash.
- **Not tested:** whether Claude passes the sentence on, and what the setting is called on the `/config` screen. The new line `@AGENTS.md` for such a worktree came up in no random repo of the count; script checks hold it in every shell.

### The search on the notes page shows the nearest notes
- **What was wrong.** Every word you typed had to be in the note. With one word that is not in it, or a whole question, the page showed nothing.
- **Now** it shows up to five notes that have some of the words, the nearest first, under a line that says that none has them all. What found something before finds the same.
- **The evidence.** Counted by a script, not with people, with 240 notes: with the first three telling words of a request the note comes on the screen in 53 of 60 searches, 7 before; with the whole question in 51 of 60, 0 before (experiment 341). On a phone's screen it was 42 and 49 of 60.
- **What to know.** For something that was never saved it can show notes that have nothing to do with it: three words did that in 43 of 60 searches, a whole question in 10 of 60. One ordinary word such as `with` can be enough. Only Chromium and English notes were tried.

### The check for secrets is faster on long text full of quotes
- **What was wrong.** A long text with many escaped quotes, such as a skill with a lot of JSON in it, took seconds to check.
- **Now** 250 KB of it take 1.2 seconds on GitHub's Windows machines with Git Bash, 1.9 before, and 1.4 on its Macs, 2.8 before. Ordinary short text takes as long as it did.
- **The evidence.** Experiment 326, the third attempt; two before it failed on other parts. The answers are the same for 12,000 made-up texts on macOS and Linux. In Git Bash that was compared after the count: 0 of 24,000 texts with another answer. That was before the changes for `CLAUDE_CONFIG_DIR` and for round brackets came into the guard, and it was not repeated with them.
- **Not touched:** the check without Git Bash, which is one of its own.

### The secret guard stops more passwords in round brackets
- **What was wrong.** `password: (...)` was stopped only when the value stood alone in one pair of brackets, right behind the sign.
- **Now** the guard also stops it with extra blanks, a second bracket, quotes or more words beside it, such as `password: (..., for prod)`.
- **The evidence.** Experiment 349, on Windows with and without Git Bash, macOS and Linux, with made-up values: 1,430 of 1,440 stopped, 120 before. No harmless text was refused that passed before, of 1,440 remarks, 1,200 ids and 27,756 lines of this repo. None of 3,795 secrets that were stopped before gets through. A note takes at most 0.35 ms longer.
- **Found by the review and repaired:** when bash cannot make a temporary file, as the bash of a Mac on a full disk, such a password in a longer note got through. This came with 349 and is in no released version. Three script checks on Linux and macOS fail without the repair. On a full disk the guard can refuse a few more notes with round brackets than usual.
- **What stays.** Without Git Bash, PowerShell lets a password in quotes through when it ends with a closing bracket of its own, such as `password: ("abc...)")`; bash stops it. One in the middle gets through in every shell. 0.2.138 lets it through everywhere. `password (x)` without a sign, a bracket behind a dash or in bold letters, and a key of hex signs with words beside it still pass. Texts in other languages than English were not tried.

### Edits from the notes page only count when you send them
- **What was wrong.** Edits you copy from the notes page carry a key and are applied at once, as your own answer. They were taken from any message with that key, whoever sent it.
- **Now** they are applied only from a message of your own. When they stand inside a tag, such as the message of another session or a channel, nothing is changed and Claude is told to say so.
- **The evidence.** Experiment 358, by script on Windows with Git Bash, macOS and Linux: 0 of 900 messages from someone else were applied, all 900 before, and 738 of 738 from the user. An ordinary request takes at most 0.4 ms longer.
- **A repair without a count of its own.** On a Mac this check was slow when a longer text with a tag stood in front of the edits: with 12 edits behind 3,600 characters the answer took 4.4 seconds, and on a busy Mac Claude Code gave up after 5, so you heard nothing. It was repaired before the release and decides the same as before (row 119).
- **What stays.** The check goes by the tags: a message that another program sends without any looks like yours. Your own edits inside a tag are refused too, also in a thread of a claude.ai project, where your words arrive inside such tags. Paste them into Claude Code itself.
- **Not tested:** nobody has tried it in a real session, or with a real message from another session.

### A save right after a one-shot session
- **What was wrong.** When `claude -p` ends, Claude Code stops the plugin's work at the end of the turn. If the plugin was writing just then, its lock stayed, and a save in the next minute was refused: "another session is writing notes and did not finish".
- **Now** the lock goes with the program, and only the program that took a lock gives it back.
- **The evidence.** Experiment 356, with sessions of the real Claude Code made to end at just that moment, and a stand-in for the model: the lock stayed after 3 of 240 on Linux and 4 on macOS, 49 and 47 before. In 4,000 aimed tries on each of the two, no program lost its lock to another.
- **What stays.** A program that is ended right after it made its lock can still leave it: 162 of the 4,000 on Linux, none on macOS. That costs a wait of up to a minute; the refused note has to be saved again. On Windows with Git Bash the repair does not help.
- **Not tested:** the lock of the sync, and Windows without Git Bash.

### The log says when a new skill was not tried
- **What was wrong.** Since 0.2.138 no step of a new skill is run without a sandbox. You were told so, but `log.md` still said "tried in a copy, 1 commands not tried".
- **Now** the log says "not tried" and why. The same holds when no copy could be made. Old lines in the log stay as they are.
- **The evidence.** A repair without an experiment of its own. Two script checks in bash and four in PowerShell fail without it. The scripted test week with 0.2.138 found the fault (experiment 343).

### Checks, and what was not tried
- Script checks: 1593 with bash 3.2; 1602 with a newer bash.
- **Each change was counted by itself, not all of them together.** The script checks ran on the whole, on Linux, macOS and Windows.
- **Without a count of their own,** each named above: the repairs from the review, the one between `CLAUDE_CONFIG_DIR` and `AGENTS.md`, and the line in the log. One line in the notes page's skill, on the nearest notes, has no check either.
- **Small gaps that the review found and that stay** are in `docs/limits.md`: a key written into Claude's own memory after `cd '<folder>'/projects`, ask mode on a full disk, and some around `CLAUDE_CONFIG_DIR`. The first two are in 0.2.138 as well.
- **Not in this version:** passwords in plain words (351 failed), a check for undo and new skills (352 failed), conventions said in passing (348 failed) and skills that fit every repo (359 failed).
- **Not tested:** sessions with a real model on the whole of this version, and a real Copilot chat.

## What else the release commit changes

- **Done on this branch already:** `docs/limits.md` for 341, 344, 345, 349, 350, 354, 355, 356 and 358, `docs/reference.md` for 345, rows 67, 68, 74, 87, 88, 94, 103, 105 and 110 of `dev/IMPROVEMENTS.md` as "waits for the version after 0.2.138", which become done with 0.2.139. Rows 107 and 108 say so already. Rows 102 and 109 stay "told, not repaired".
- **Under `plugin/`, in no counted patch,** to be named in the release: the words on the nearest notes in `skills/notes-page/SKILL.md`, the comment on subagents in `hooks/lib/rules.sh`, row 107 in `hooks/lib/try.sh` and `hooks/win/try.ps1`, the repair between 344 and 345 in `hooks/lib/note.sh` and `hooks/win/si.ps1`, and the repairs from the review around `CLAUDE_CONFIG_DIR` in `hooks/lib/old-notes.sh`, `hooks/secret-guard.sh`, `hooks/si.sh`, `hooks/win/secret-guard.ps1` and `hooks/win/si.ps1`.
- **`evals/data/results.json`:** E326, E341, E344, E345, E349, E350, E354, E355, E356, E358 (and 329 and 332, which failed). Then `evals/build.py` and the README's pictures, where matplotlib and fonttools are there.
- **`dev/SCOREBOARD.md`:** 341, first words 53 of 60, with the 43 and 10 of 60 beside it.
- **`dev/HANDOFF.md`, `dev/ROADMAP.md`, `evals/analysis/README.md`:** the lines that say "the next version" about 326, 341, 344, 345, 349, 350, 354, 355, 356 and 358.
- **Drafts** of the released experiments, `slow-checks`, `notes-page-nearest`, `worktree-agents`, `worktree-second`, `config-dir`, `front-matter`, `agents-said`, `round-349`, `lock-left`, `page-own` and `system-services`, move to `evals/analysis/experiments/` with their records. 347 was not run and stays a draft.
