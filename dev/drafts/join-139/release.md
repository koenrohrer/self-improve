# Draft of the changelog for 0.2.139, and what else the release changes

Written on 2026-12-26. 341 and 326 have passed and were counted; row 107 is a small repair without a count. `<350>` marks what waits for that experiment: if it does not pass, there is no release yet. 321, 344, 345 and 348 get a section of their own if they have passed by then.

## 0.2.139
<350: the opening line. It closes a gap in the sandbox of 0.2.138, so it comes first.>

- <350: one line.>
- The search on the notes page shows the nearest notes when none has all of your words.
- The check for secrets takes about half the time on long text full of quotes.
- The plugin's log no longer says that a new skill was tried when it was not.

### <350>
<Its text: what a trial could change from inside the sandbox, what holds it now, how to see whether something was changed, the evidence, what is not covered.>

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

Script checks: <1552 with a newer bash as of run 51903651670; count again with 350>.

## What else the release commit changes

- **Done on this branch already:** `docs/limits.md` for 341 (it says 0.2.139), rows 74, 105 and 107 of `dev/IMPROVEMENTS.md` as "waits for the version after 0.2.138", which become done with 0.2.139.
- **Under `plugin/`, in no counted patch,** to be named in the release: the words on the nearest notes in `skills/notes-page/SKILL.md`, the comment on subagents in `hooks/lib/rules.sh`, and row 107 in `hooks/lib/try.sh` and `hooks/win/try.ps1`.
- **`evals/data/results.json`:** E326, E341 and `<350>`. Then `evals/build.py` and the README's pictures, where matplotlib and fonttools are there.
- **`dev/SCOREBOARD.md`:** 341, first words 53 of 60, with the 43 and 10 of 60 beside it.
- **`dev/HANDOFF.md`, `dev/ROADMAP.md`, `evals/analysis/README.md`:** the lines that say "the next version" about 326 and 341.
- **Drafts** of the released experiments, `slow-checks` and `notes-page-nearest`, move to `evals/analysis/experiments/` with their records. 347 was not run and stays a draft.
