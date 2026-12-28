# Draft of the changelog for 0.2.140, and what else the release changes

Written on 2026-12-28. 360, 361, 362, 363, 366, 367, 370 and 372 have passed. **Still open:** the owner's word on 367, and on the sentence that names 368.

## 0.2.140
A new install could save without asking you first. This version closes the two ways that were found.

- A new install asks before it saves, also beside notes from an earlier install and when you install it in an open session.
- After you remove the plugin or switch it off, Codex and Copilot get no more notes from it.
- Edits from the notes page are applied behind a long text too, up to about 20,000 characters; behind more, Claude is told that they were not.
- A note that goes on in the next line is one note: shown, changed and removed whole.
- On the notes page an edit reaches the note it was shown on, and every repo is on the page.
- With sync on, the reply says when a corrected note goes from your other computers, and why.
- After an import from several files the reply names every undo that takes it back.
- In ask mode a command that writes over your `CLAUDE.local.md` is stopped too when its path stands in quotes and has a blank in it, and on a full disk.
- The secret guard sees two more ways to write a key into Claude's folders, and the check of saved files finds a password behind a blank line.
- In VS Code's Copilot on Windows an open notes file no longer costs a new chat your notes, and the guard stops more ways to write a key into them.

### A new install asks first, in two more cases
- **What was wrong.** The README says that a new install asks before it saves. Two kinds did not. When notes were there already, kept from an earlier install or brought from another computer, the plugin took you for someone who had used it before. And when you installed it in an open session and typed `/reload-plugins`, it had not set itself up yet. In both cases it saved without asking, and showed no welcome.
- **Now** it asks first in both cases and shows the welcome once. Nothing changes for you if you have settings or a log of the plugin.
- **What to do** if this happened to you with an older version: say "switch to ask mode" once.
- **The evidence.** By script on Linux, macOS and Windows with and without Git Bash, in made-up homes. Beside old notes it asked first in 315 of 315, 90 before (experiment 367). In an open session it asked first in 225 of 225, 0 before, and in the real Claude Code 2.1.358 with a stand-in for the model (experiment 370). Nothing changed for people with settings or a log: 270 of 270, and 405 of 405.
- **A departure from our own rule.** The plan of experiment 367 was pushed before its run, but to a branch and not to `main`.
- **What stays.** In an open session the plugin's rules arrive only when the next session starts, so start a new one after the install. A disk that is full at the very first start still leaves automatic mode.
- **Not tested:** whether a real model shows the welcome.

### After a removal, Codex and Copilot get nothing more
- **Whom it concerns.** Only those who had switched on their notes for Codex or Copilot.
- **What was wrong.** Claude Code leaves the files of a removed plugin on the disk for a while. The hook in the other app went on using them, so that app still got your notes and could still save.
- **Now** it gets nothing and saves nothing after a removal, or while the plugin is switched off.
- **The evidence.** Experiment 367 as well, with the real `claude plugin` commands: nothing handed over or saved in any case, both before in every case.
- **What stays.** A plugin that is switched off for one project only still gives its notes to the other apps. Say "stop giving my notes to Codex" (or Copilot) before you remove the plugin, so that its hook goes too.
- **Not tested:** Codex and Copilot themselves.

### Edits from the notes page behind a long text
- **What was wrong.** Edits you copy from the notes page were only found in the first 4,000 characters of a message. Behind a longer text nothing was changed, and nobody said so.
- **Now** they are applied behind up to about 20,000 characters. Behind more, Claude is told that they were not and that you have to paste them in front or by themselves.
- **The evidence.** Experiment 363, by script on Linux, macOS and Windows with Git Bash: 504 of 504 messages with your own edits applied, 5 before. Behind more, Claude was told in 270 of 270. An ordinary request takes at most 0.2 ms longer.
- **What stays.** The limit is reached sooner with letters like ä or 日 where bash counts bytes, as in Git Bash on GitHub's Windows. With 12 edits the longest call took 3.6 seconds there; Claude Code ends it after 5.
- **Not tested:** a real session, and whether Claude passes the sentence on.

### A note that goes on in the next line
- **What was wrong.** When a note was wrapped by hand or by a formatter, the notes page showed its first line only. Removed or changed, there or by Claude, the rest stayed in the file and was still loaded.
- **Now** indented lines behind a note belong to it. It is shown, changed and removed whole, and undo brings it back, on one line.
- **The evidence.** Experiment 366, by script on Linux, macOS and Windows with Git Bash, with 24 pairs of files for each of two seeds: every change and removal took the whole note. Before, something stayed behind or nothing was done 21 and 20 times.
- **What stays.** Without Git Bash it is as before. A line that is not indented, or stands behind a blank line, still counts as your own text. Ask mode still guards such a note by its first line only against shell commands and file edits. When Claude removes a note it found itself, your own words in the lines below it go too; the reply names them, and undo brings them back. When a topic lies in both notes folders, joining them can still lose or move a second line, and `undo` of a saved note leaves a second line that you added by hand.

### The notes page: the right note, and all of them
- **What was wrong.** An edit could reach another note than the one shown, for example with the files `My_Tool.md` and `my-tool.md`. A note that lay in both notes folders came back after it was removed. The 21st and later repos were missing. The page said that it keeps itself current, also when that was switched off.
- **Now** an edit reaches the note it was shown on, every repo is on the page, and the page says when it is not rebuilt by itself. When a save moves a topic out of the notes that are always loaded, the reply names it.
- **The evidence.** Repairs without an experiment of their own. New script checks fail without them; they run on Linux, macOS and Windows with Git Bash, in Chrome.
- **What stays.** A save under the name `self-improve-index` says "Saved:" and is lost, because that is the name of the plugin's own list.
- **Not tested:** Firefox and Safari.

### With sync on, the reply says when a corrected note goes elsewhere
- **What was wrong.** Some notes are not shared: over 4,000 characters, with an `@` in front of a path, with a sign that cannot be seen, or with a secret in them. When you corrected a shared note into one of these, the old line went from your other computers and the new one never arrived. Nothing said so.
- **Now** the reply says it and gives the reason, also for an edit or an undo from the notes page.
- **The evidence.** Experiment 360, by script on Linux, macOS and Windows with Git Bash: 138 of 138 such notes were named with the right reason, 0 before, and the sentence never came where it was wrong.
- **What stays.** The old line still goes. A line you change in the file yourself, or a note that is removed and saved anew in two steps, gets no such sentence.
- **Not tested:** whether Claude passes it on.

### After an import from several files the reply names every undo
- **What was wrong.** An import saves each file as a change of its own. One undo took back the last file only, and nothing said that there was more.
- **Now** the reply names the undo for each file, and Claude is told to run all of them when you want the import undone.
- **The evidence.** Experiment 361, by script on Linux, macOS and Windows with Git Bash: the named undos took back all of the import in 389 of 389, one undo in none.
- **What stays.** The sentence stands in that reply only. Later, "show the history of my notes" lists the changes. An undo that is stopped halfway still cannot be finished; a repair for that did not pass its test.
- **Not tested:** whether Claude really runs every undo.

### Ask mode stops two more ways to lose a line you told
- **A path in quotes with a blank in it.** `echo x > '/a b/CLAUDE.local.md'` was let through, although `rm` on the same file was refused. Now it is refused too. Experiment 362, by script on Linux, macOS and Windows with and without Git Bash: 3,100 of 3,100 such commands refused, 643 before, and none of 3,100 harmless ones more. An ordinary command takes at most 3 ms longer; one with 40 KB of quotes and such a path in a text took up to 4.4 seconds.
- **A full disk.** When bash could not make a temporary file, a command that changes a told line went through: every one with the bash of a Mac, elsewhere only very long ones. Now it is refused as usual. A repair without an experiment of its own: in a comparison of 800 made-up commands on Linux, none of the 389 that are refused otherwise got through.
- **What stays.** A path that comes out of a variable is not seen, nor such a write in backticks and a few other rare forms; `docs/limits.md` names them. A command of 200 KB with very many quotes takes 6.6 seconds on Linux, and on macOS and in Git Bash it is refused after about 15.

### Secrets: three gaps closed
- **A quote that ends early.** After `cd '/home/you/.claude'/projects` a key could be written into Claude's own memory. With `CLAUDE_CONFIG_DIR` set, a quote right in front of the folder's name hid it in the same way. Both are seen now, in bash and in PowerShell.
- **A password behind a blank line.** The check of files that are saved already looks at forty lines at a time, and could miss a password that stands alone below "password:". `/self-improve:doctor`, the sync and the copying of old skills use it. On a Mac it also missed a key behind a zero byte.
- **What to do** if you copied old skills with 0.2.139: run `/self-improve:doctor`.
- **Without Git Bash** the guard now also watches a folder named in `CLAUDE_CONFIG_DIR` that has only letters such as `工作` and a blank in its name. The check of old skills no longer holds up saves from other sessions.
- **The evidence.** Repairs without an experiment of their own. Each has script checks that fail without it. In comparisons with 24,000 made-up commands for each of the two quotes, nothing that was refused before got through.
- **What it costs.** A command with a key in it that only reads a file by such a path can be refused too.

### VS Code's Copilot on Windows
- **What was wrong.** When another program held one notes file open, a new chat got no rules and no notes at all, and said that your computer does not let the plugin's scripts run. That sends you to your IT department for nothing. And the secret guard missed a key in some unusual patches: with a blank before the file's line, by the short Windows name of the folder (`CLAUDE~1`), and in a file that a patch moves into the notes.
- **Now** the chat gets the rules and all other notes, and names the file that was held. Those patches are refused.
- **The evidence.** Experiment 372, on GitHub's Windows machines, in VS Code 1.151.1 itself with a stand-in for the AI: six of six patches with a key refused, none before, and four of four harmless ones taken. Of 512 script checks all pass in PowerShell 5.1 and in 7, 502 with 0.2.139.
- **How it was counted.** The four parts had been counted before, as experiment 368, but the plan of those counts was never on `main`. So they count as trials, and 372 counted everything once more with its plan on `main` first.
- **What stays.** A shell command that uses the short name gets through, and a moved file above 200 KB is not looked into. One patch that puts a key into a project file and also changes a note is refused as a whole.
- **Not tested:** a real Copilot chat with a real model, a company's laptop, and how much longer the guard takes on a patch that moves a file.

### Checks, and what was not tried
- Script checks: <number> with bash 3.2; <number> with a newer bash.
- **Each change was counted by itself.** The tests of 360, 361, 362, 363, 366 and 370 then ran once more, in part, on the whole version and passed, and so did every script check on Linux, macOS and Windows.
- **Without an experiment of their own,** each named above: the notes page's repairs, ask mode on a full disk, and the three gaps for secrets.
- **Not in this version:** finishing an undo that was stopped halfway, and a rule said in passing that goes only where its reason holds. Both failed their tests.
- **Not tested:** sessions with a real model on this version, and a real Copilot chat.

## What else the release commit changes

- **Done on this branch already:** the eight records in `evals/analysis/experiments/300-399/`, `evals/data/results.json`, `topics.json`, the experiments page and its index, `dev/GOLDEN.md` (but the version in its heading), `dev/ROADMAP.md`, `evals/analysis/README.md`, `dev/SCOREBOARD.md` (362), the rows of `dev/IMPROVEMENTS.md`, `docs/limits.md`, `docs/reference.md`, and the count on the front page and in `evals/README.md`: **339 experiments, 151 changed the plugin, 188 changed nothing.**
- **Left to the release:** the version (`dev/release.py bump`, `plugin_version`, the heading in `dev/GOLDEN.md`), this entry with its number of checks, `dev/HANDOFF.md` ("not released yet", "Released:"), and `evals/build.py` and `dev/readme_art.py`: the pictures `assets/readme/evidence-*.svg` still say 331 and 143. matplotlib and the typefaces are not on the machine this was written on; the page and the index were built with `evals/experiments_page.py` alone.
- **367:** the audit stops on it until the owner has decided (`dev/release_audit.py`; nothing was added there).
- **368:** the audit stops on the sentence that names it, too. It names only the first breach of a step, so 368 shows up only once 367 is settled (tried in a throwaway copy, 2026-12-28). The owner decides on both.
- **Under `plugin/`, in no counted patch,** named in the entry: rows 114, 115, 116, 121, 122 and 129, and what the two reviews found (`dev/drafts/join-140/README.md`).
