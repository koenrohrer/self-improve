# The version after 0.2.136: what the final join needs

Written on 2026-12-25. **Counted on the same day: 296, 297, 300, 304, 305 and 307 hold, 295 and 299 do not and are out.** What went out as 0.2.137 is `ac72c5bb` on `side/next-join`, on top of the released 0.2.136 (`0f8c3267`): the counted join `634eb6cb` without those two. Everything below down to "The count" was written before it.

**290 and 298 are not in 0.2.136:** each failed one condition of its count. The join was built on a stack that held both, and 295 (the brackets) and 296 (`try_cp`, `try_private`, and the same in PowerShell) need them. So both come with this version, as second attempts: experiment 307 for 298, first in line (`dev/drafts/try-home/second.md`), and 304 for 290 (`dev/drafts/secret-brackets/second.md`). If 307 fails, 296 cannot go out as it is; if 304 fails, the part of 295 on round brackets cannot.

## The trial and the count

`python3 dev/drafts/next-version/jobs.py trial|count <v> 7=<commit> 295=<commit> 300=<commit> 297=<commit> [first seed]` puts the jobs of all eight plans behind the usual checks, on a `ci/` branch.

**Who is compared with whom.** Several experiments change the same thing, so the released version is not always the right r. The first trial used it nearly everywhere, and three conditions answered for a neighbour instead of the change they are about. Since then, and before the count:

| Experiment | r | v |
|---|---|---|
| 298, 296, 299 | released 0.2.136 | the join |
| 290 | released 0.2.136 | the join without 295 |
| 295 | the join without 295; in condition 8 (a long log) released 0.2.136 | the join |
| 305 | the join with 7 seconds | the join |
| 300 | the join without 300 | the join |
| 297 | the join without 297 and 300 | the join without 300 |

The four other commits are kept on `side/next-arms`. They are made from the join by taking the change back, and anew whenever the plugin of the join changes. No condition and no limit was touched by this.

**The commits of the count:** the released 0.2.136 is `0f8c3267`; the join `634eb6cb` (later commits of `side/next-join` change nothing in `plugin/`); the join without 295 `8abb9c68`, without 300 `4b736d7e`, without 297 and 300 `d168223b`, with 7 seconds `a9dc0a5c`.

## The trials, all on GitHub's machines

| Trial | Run | Join | Seeds | What it showed |
|---|---|---|---|---|
| 1 | 51766597353 | `260b93af` | 4 to 6, 51 to 53 | Faults in the join and in the probes, and arms that answered for a neighbour (table above). Repaired. |
| 2 | 51779710954 | `47471554` | 7 to 9, 51 to 53 | 298, 295, 296 and 305 hold. 290 fails condition 5: on a Mac the end of a turn took 5.5 ms longer, the limit is 5. bash 3.2 of the Mac could not read one line of the join. 297 and 300 gave no result, as one commit was missing on GitHub. Repaired. |
| 3 | 51787087064 | `b12f20bb` | 4 to 6, 51 to 53 | 298, 290, 295, 296, 297 and 305 hold. 299 fails condition 6: PowerShell 5.1 took 350 ms longer in a session of 400 messages, the limit is 300; and condition 2, as its probe had too few cases for PowerShell. 300 fails condition 4 through its probe. Repaired. |
| 4 | 51797486145 | `c5c98402` | 1 to 3, 51 to 53 | All eight hold in every condition that a trial can answer, but condition 8 of 295 was asked against the wrong r (below): 163 of 164 jobs passed, and `docs` failed only over the number of checks in the changelog, which is written at the release. Not answered: condition 6 of 304 and 295 (a quiet Mac), condition 8 of 299 (the sealed phrases). The judges of 305, 299, 297 and 300 said NO to the script checks, because they took the jobs of their neighbours for script checks and missed them; repaired after this trial, before the count. |
| 5 | 51809425214 | `a63a89c1` | 4 to 6, 51 to 53 | 298 and 296 hold, 300 too. 304 fails condition 5 on one of three Macs (30 KB of notes: 13.2 ms longer than 105.8, the limit is a tenth). 305 fails condition 4 (Git Bash on Windows with four busy processes a core: an answer after 25.28 s, the limit is 25). 295 fails condition 5 on one of three Macs (a note with an id: 1.07 ms, the limit is 1). 299 has no result on one Mac: the new version was never unpacked there. `docs` failed only over the number of checks in the changelog. |
| 6 | 51817704726 | `634eb6cb` | 4 to 6, 51 to 53 | All eight hold in every condition that a trial can answer; one of the three macOS jobs of 295 was still running when the plans were sent. 30 KB of notes now take at least 4.3 ms less than in 0.2.136 on every machine; the slowest answer of 305 took 21.2 s. Red were `docs` (the changelog) and the four jobs with `test_import.py`: that check cut a fixed number of lines off the guard, whose end had grown. The check is repaired, the plugin is not touched by it, and all script checks run again with the count. |

Between trials 4 and 5 only `win/find-secret.ps1` changed: condition 8 of 295 had been asked against the wrong r, and against 0.2.136 PowerShell missed it. The plan of 295 has the story.

Between trials 5 and 6 three things changed. **The plugin:** `secret-guard.sh` asked three times whether a text holds a word that names a secret, and now asks once. On Linux 30 KB of notes without such a word take 6 to 7 ms less than in 0.2.136, before it was 2 to 4 ms less; 15,000 made-up texts got the same answers as before. **The plugin again:** in ask mode the guard starts a second shell for the lines the user told. On a very busy Windows machine that takes about ten seconds for 200 KB, so it is no longer started when less than 3 of the 15 seconds are left; the text is then refused as too long, as it was before, only sooner. **The test jobs:** both versions were unpacked in one chain of `&&`, and in such a chain the shell goes on without a word when a part that is not the last fails. On one Mac the new version was never unpacked, and its probe counted 1,590 calls without an answer. Now every step has its own line, and a job whose plugin is missing stops red. Which part failed on that Mac is not known: the log has no message. A first start of trial 6 (51815819750) was stopped before anything was read, because the second change was not in it.

No limit was changed after a trial. What was changed is the plugin, the probes and which commit is r.

**Seen beside the plans: the end of a turn in PowerShell.** Condition 5 of 304 measures the end of a turn in Git Bash only. In PowerShell a turn in which nothing changed takes 141 to 185 ms longer than in 0.2.136, which itself takes 354 to 529 ms (run 51802760914, `c5c98402` alone, 5.1 and 7, two seeds, 15 pairs each; 0.2.136 against itself: 2 to 6 ms; Git Bash: 4 ms). That is over the 40 ms the plan allows for Windows, where nobody had measured. The cause is `7fd39e60`: PowerShell now reads every note at the end of each turn, so that a value taken out by hand leaves the record. It is in the background, so nobody waits for it. It stays in this version and is named in `docs/limits.md`; experiment 306 looks at the dates first, in the version after.

**On a quiet Mac, condition 6 of 304 and of 295:** `timing.py` of `E281-set/` with seed 8334, once, on the released 0.2.136 (`0f8c3267`), the join without 295 (`8abb9c68`) and the join (`634eb6cb`), right after each other. For 304 the limits of 281 are asked of `8abb9c68`. For 295 they are asked of `634eb6cb`, and its slowest and middle text are compared with those of `8abb9c68`. The seed was settled here, before the count, and nobody has used it.

The plans, probes and judges are on `main` before the count. Then one count, judged once.

Count seeds, none used so far: 295: 8304 to 8306. 296: 7421 to 7423 (large projects) and 7431 to 7433 (Windows without Git Bash). 297: 9701 to 9703. 299: 8991 to 8993. 300: 9711 to 9713. 305: 9721 to 9723. 307: 7441 to 7443. 304: 8331 to 8333.

The phrases for the count of 299 lie sealed in the project's files (`next-version/phrases-count.json`). Nobody who works on the word list opens them. They are put beside `dev/drafts/last-word/probe.py` for the count and not before.

## The count

Run [51826854304](https://github.com/koenrohrer/self-improve/actions/runs/51826854304), commit `4b23e683`, plugin `634eb6cb`. 170 of 171 jobs passed; `docs` failed only over the number of checks in the changelog. Each experiment's result is under its plan. The release session judged the same logs a second time and got the same answer in every line.

| Experiment | Verdict |
|---|---|
| 296, 297, 300, 305, 307 | hold |
| 304 | holds, with condition 6, the time on a quiet Mac, measured after the run (below) |
| 295 | conditions 1 and 3 do not hold: 91% and 90% caught, 95% needed; 65 of 11,970 harmless ids refused |
| 299 | condition 8 does not hold: 43 of 300 unseen noes missed, 15 allowed; 3 of 10 requests done, 8 needed |

- **The judges of 304 and 295 were called twice.** The first time `SEEDS` was set. Then they expect the words of the trials, found none in a count, and said NO to everything. The second call is the one their help gives for a count. Logs and limits were the same.
- **Whoever repeats the judging** takes the tree of `4b23e683`. Five of the eight judges read the list of jobs from the workflow file beside them. `main` has had a new job, "scope", since, and from there 297, 299, 300 and 305 wrongly say NO.

## The version without 295 and 299

`ac72c5bb` is `634eb6cb` with these two taken back, as a commit on top, so a branch that stands on the old join loses them by a normal merge. `lib/words.sh` is gone. `lib/own.sh` and `win/own.ps1` are those of 0.2.136 but for the number of seconds. `secret-guard.sh` and `win/find-secret.ps1` are those of `8abb9c68`, the counted join without 295.

**The told lines when time runs out belong to 305, and stay.** In ask mode the guard starts a second script that looks for lines the user told; it is not started when less than 3 of the 15 seconds are left. That script was in 0.2.136 already, and the part was made for condition 4 of 305. Only 299's own part inside that script leaves.

**So what goes out is not to the letter what was counted.** 305, 297, 300, 296 and 307 were counted with 295 and 299 inside; only 304 was counted without 295, but with 299. That is why the checks and the six probes run once more on `ac72c5bb`, with trial seeds (run 51835025541, seeds 7 to 9 and 51 to 53). This is a check of the join, not a second judgement. **All six hold on it,** in every condition a trial can answer: 135 of 136 jobs passed, `docs` failed only over the number of checks in the changelog. 307: 0 of 189 folders copied. 296: at least 20 of 20 broken skills caught, 0 of 540 good ones refused, and again 156 of 240 with a part missing. 304: at least 99 of 102. 305: 5 of 108 harmless texts refused as too long and 45 with 7 seconds, the slowest answer after 16.9 s. 297 and 300: every condition.

On a quiet Mac, `timing.py` with seed 8334 now takes `0f8c3267` and `ac72c5bb` only. For 304 the limits of 281 are asked of `ac72c5bb`. **Measured once on 2026-12-25, both hold:** the slowest text took 1,164 ms with `ac72c5bb` and 1,485 ms with `0f8c3267`, the limit is 1,500; the numbers are under the plan of 304.

## Texts for the work list

"Done when" stays as it is in every row. `{{...}}` comes from the judges of the counts. Rows 3 and 40 are written by the release of 0.2.136 from the count of 292 and need nothing here, unless that count fails.

- **Row 13**, only after the counts of 291, 297, 300 and 305: put "accepted by the owner" in place of "part done", and end the state with: "Since {{N}} the plugin's own saves stop too when the check gives no answer (experiment 300), and so do file edits of `CLAUDE.local.md` (experiment 297). The check has 15 seconds instead of 7 in Claude Code (experiment 305); Copilot keeps 7, because it waits only 10. **Accepted by the owner on 2026-12-25, as a named limit:** what a shell command writes while the check is broken or too slow goes through unchecked. Stopping it would stop all shell work."
  If 305 fails, its sentence is left out and the row says what the count showed.
- **Row 23**, needs no count: "**accepted by the owner on 2026-12-25, not done.** Experiment 224: no difference shown for rules used in one repo, 48 of 48 in all three arms, 40 stand-in sessions each. The built-in memory was played from its documentation, because its own wording is not public. The comparison with the real one is not made: it would cost about 120 sessions and change nothing for users."
- **Row 41**, only after the counts of 291, 297 and 300: as row 13, without the sentence on 305.
- **Row 50**, only after the count of 292: put "accepted by the owner" in place of "part done", and "**Accepted by the owner on 2026-12-25, as named limits:**" in place of "**Not met:**" in front of the folder reached through a link or a short name and the others named there.
- **Row 70**: "part done", not "done". A line cut out by hand is clean at the end of the turn (24 of 24 made-up cases in bash on Linux, a trial, with `c5c98402`). Three gaps stay, 32 cases of that trial, none worse than in 0.2.136, where all 66 cases kept the value: a whole file deleted or renamed (`working-style`, `conventions`, `about-me`, and topics outside the session), an older copy put back with its old date, and a line cut out while another session holds the lock. Experiment 306 repairs them, in the version after this one. PowerShell was not probed. The changelog and `docs/limits.md` name the gaps.
- **Rows 64, 68, 69** (295), **65, 66, 67** (299) and the numbers that `side/stack-136` gave to later rows (72, 73): their experiments' plans have the text. The numbers are looked up in the released list first.

## Experiment 284 (row 12)

Its plan and its `world.py` name 0.2.135 (`2f6c770c`), and 0.2.136 changes the check for secrets. Before the first session, put the version that is installed then into both: in `E284-old-secrets-in-the-notes.md` the line "**v:**" and the sentence on what the scan names, in `E284-set/world.py` line 4 and `ARMS`. Then run `try.py` again, since the sentence is about what that version's scan names. That is a change before any session, so the plan stays valid. The same holds for 282 and 283, which name the same commit; 283 also has a patch on top that must still apply.

## What cannot be tested here

- A real Copilot chat, Windows 10 and 11, a computer whose administrator limits PowerShell.
- A real session with a model for any part of this version.
- On the owner's Mac: bash 3.2 and the timings at rest, as far as the plans ask for them.

## Seen in the review, before the count

A session that had not written any of it read and ran the join `4fec6ca4` (plugin `634eb6cb`) on Linux and found nothing grave. Two things are worse than in 0.2.136 and belong in the changelog: in ask mode "oops, undo" brings a removed line back only after one more question, and a checksum in round brackets behind the name of a secret is refused. Neither is a case of a plan here, so no condition is touched, and the plugin stays as it is. The first left with 299. The second is in `docs/limits.md` and, with the wordings that still get a password past the guard, in row 77 of `dev/IMPROVEMENTS.md`.
