# Draft of the changelog for 0.2.139, and what else the release changes

Written on 2026-12-26. 326, 341 and 344 have passed; row 107 is a small repair without a count. `<350>` marks what waits for that experiment: if it does not pass, there is no release yet. 345 and 348 get a section of their own if they have passed by then.

## 0.2.139
<350: the opening line. It closes a gap in the sandbox of 0.2.138, so it comes first.>

- <350: one line.>
- A repo note you teach in a worktree is kept in the main folder, when that has notes already.
- An `AGENTS.md` stays loaded beside an empty `CLAUDE.md` when the first repo note is saved.
- The search on the notes page shows the nearest notes when none has all of your words.
- The check for secrets takes about half the time on long text full of quotes.
- The plugin's log no longer says that a new skill was tried when it was not.

### <350>
<Its text: what a trial could change from inside the sandbox, what holds it now, how to see whether something was changed, the evidence, what is not covered.>

### Repo notes from a worktree, and an empty `CLAUDE.md`
- **What was wrong.** A repo note taught in a worktree such as `.claude/worktrees/x` lay in a file that git ignores, and went away with the worktree. From there ask mode also let a shell command delete the main folder's repo notes. And in a repo with an `AGENTS.md` and an empty `CLAUDE.md`, the first repo note made Claude Code stop loading `AGENTS.md`, without a word.
- **Now** such a note goes into the main folder's `CLAUDE.local.md`, when that file has text in it. Ask mode refuses the command from the worktree too. A `CLAUDE.md` with only blanks and comments counts as none, so `AGENTS.md` stays loaded.
- **What stays.** The first repo note of a repo still goes with its worktree, and the reply says so: a new file in the main folder would end the loading of `AGENTS.md` elsewhere in the repo. So does a note in a worktree beside the repo. A `CLAUDE.local.md` made before this version is not changed.
- **The evidence.** Experiment 344, by script on Windows with and without Git Bash, macOS and Linux: no line was lost in 330 random series, and rules and notes were loaded as they should be in the real Claude Code 2.1.358 with a stand-in for the model. A sync takes as long as before (at most 1.02 times). It is the second attempt: the first (332) failed on that time, which was measured unevenly.
- **Not tested:** an interactive session, whether Claude Code really removes a clean worktree at the end, and a user's own Windows computer.

### The search on the notes page shows the nearest notes
- **What was wrong.** Every word you typed had to be in the note. With one word that is not in it, or a whole question, the page showed nothing.
- **Now** it shows up to five notes that have some of the words, the nearest first, under a line that says that none has them all. What found something before finds the same.
- **The evidence.** Counted by a script, not with people, with 240 notes: with the first three telling words of a request the note comes on the screen in 53 of 60 searches, 7 before; with the whole question in 51 of 60, 0 before (experiment 341). On a phone's screen it was 42 and 49 of 60.
- **What to know.** For something that was never saved it can show notes that have nothing to do with it: three words did that in 43 of 60 searches, a whole question in 10 of 60. One ordinary word such as `with` can be enough. Only Chromium and English notes were tried.

### The check for secrets is faster on long text full of quotes
- **What was wrong.** A long text with many escaped quotes, such as a skill with a lot of JSON in it, took seconds to check.
- **Now** 250 KB of it take 1.2 seconds on GitHub's Windows machines with Git Bash, 1.9 before, and 1.4 on its Macs, 2.8 before. Ordinary short text takes as long as it did.
- **The evidence.** Experiment 326, the third attempt; two before it failed on other parts. The answers are the same for 12,000 made-up texts on macOS and Linux. In Git Bash that was compared after the count, on this version: 0 of 24,000 texts with another answer.
- **Not touched:** the check without Git Bash, which is one of its own.

### The log says when a new skill was not tried
- **What was wrong.** Since 0.2.138 no step of a new skill is run without a sandbox. You were told so, but `log.md` still said "tried in a copy, 1 commands not tried".
- **Now** the log says "not tried" and why. The same holds when no copy could be made. Old lines in the log stay as they are.
- **The evidence.** A repair without an experiment of its own. Two script checks in bash and four in PowerShell fail without it. The scripted test week with 0.2.138 found the fault (experiment 343).

Script checks: <1571 expected with 344, by the 1569 here as root; take GitHub's number, with 350 in it>.

## What else the release commit changes

- **Done on this branch already:** `docs/limits.md` for 341 and 344 (it says 0.2.139), rows 74, 88, 94, 103, 105 and 107 of `dev/IMPROVEMENTS.md` as "waits for the version after 0.2.138", which become done with 0.2.139.
- **Under `plugin/`, in no counted patch,** to be named in the release: the words on the nearest notes in `skills/notes-page/SKILL.md`, the comment on subagents in `hooks/lib/rules.sh`, and row 107 in `hooks/lib/try.sh` and `hooks/win/try.ps1`.
- **`evals/data/results.json`:** E326, E341, E344 (and 332, which failed) and `<350>`. Then `evals/build.py` and the README's pictures, where matplotlib and fonttools are there.
- **`dev/SCOREBOARD.md`:** 341, first words 53 of 60, with the 43 and 10 of 60 beside it.
- **`dev/HANDOFF.md`, `dev/ROADMAP.md`, `evals/analysis/README.md`:** the lines that say "the next version" about 326, 341 and 344.
- **Drafts** of the released experiments, `slow-checks`, `notes-page-nearest`, `worktree-agents` and `worktree-second`, move to `evals/analysis/experiments/` with their records. 347 was not run and stays a draft.
