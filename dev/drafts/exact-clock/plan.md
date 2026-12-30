# Experiment 386 (row 161): the exact clock for pasted edits. Dropped before its count

**What came out.** The repair works for its fault, but the hook can't be kept under Claude Code's 5 seconds in every case. So the old clock stays, and row 161 becomes a known limit. Nothing was counted, and nothing under `plugin/` changed. That rule was set by the review before the trial that shows it.

**The fault.** The prompt hook looks at pasted edits for 3 seconds, or 4 for a list of up to 12, by bash's `SECONDS`. That clock counts whole seconds of the day, so it says 3 anywhere from 2 to 3 seconds after the start. On GitHub's Windows machines the last look for 25 edits begins about 2 seconds after the start, and now and then it is cut. The edit then stays open on the page, and the user is told to press Copy and paste again. Nothing is lost.

**Why there is a limit.** Claude Code ends the prompt hook after 5 seconds. An ended hook answers nothing: what it saved stays saved, but nobody is told, and what was to wait is not written down.

**What was tried** (`variant.patch`): bash's exact clock, `EPOCHREALTIME`, counted from the start of the script, with any decimal sign. A long list 3.0 seconds, a short one first 3.0 and then 3.5.

**What it showed**, on Windows machines of GitHub (windows-2025), with `late.py`, which starts the hook with the command from `hooks.json` and takes its whole time. The look at the last edit was held back until just before the limit; it finds a secret, so the note command runs behind it.

| | Runs | Over 5 seconds | The others |
| --- | --- | --- | --- |
| trial 1 (run 52857359062): both lists 3.0 seconds | 80, 10 of them cut before the last look | 0 | slowest 4.26 |
| trial 2 (run 52858035894): short list 3.5 seconds | 80 | **1, at 7.22** | slowest 4.17 |

- The 7.22 seconds came with a long list, limit 3.0, as the very first run on a fresh machine: the last look began in time, at 3.01, and what follows took 4.2 seconds instead of about 0.7. The clock had nothing to do with that. Why it took so long was not looked into; it was the first run on that machine, and a person's computer has such first runs too.
- The released version can meet the same, because it may also begin a look just before 3 seconds. The exact clock lets it do so more often. In exchange it spares the user one more paste now and then. An unreported save is the greater harm.
- With 3.0 seconds a short list was cut in 10 of 40 runs: the edits themselves take the first 2 seconds. With 3.5 in 0 of 40.
- With nothing held back, 20 runs each: a long list was cut in 0 with the released version and in 0 with the change; a short one in 1 and in 0. All ended within 3.8 seconds.
- `sifted` on two machines (run 52856399028): 8 of 8 runs reached the last edit, 4 of them without the change.

**Not run:** the 80 counted runs of `sifted`, and every script check with the last form. With the first form 67 of 68 jobs passed (run 52854394303), all but the changelog's count.

**If someone takes it up again:** the time after the last look has to shrink, not the clock. What takes that time was not measured part by part.

## Texts for the shared records

**Row 161**, last column: known limit. The exact clock was tried and left out (experiment 386, `dev/drafts/exact-clock/plan.md`): it reaches the last edit, but in 1 of 150 runs at the worst moment the hook took over 5 seconds, and then the user would not be told what was saved.

**`docs/limits.md`**, at the entry on editing on the notes page: On Windows, one or a few edits of a pasted list can stay open, mostly when one of them holds something that looks like a secret. The reply says how many; press Copy on the page and paste again. Nothing is lost.
