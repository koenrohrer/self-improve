# Experiment 387: "undo your last save" is the user's yes in ask mode (row 153)

Written down before the count. For row 153 of `dev/IMPROVEMENTS.md` and for nothing else. By script, with made-up notes in a made-up home folder; no session with a model.
The owner allowed this loosening on 2026-12-31: "undo your last save" counts as their yes in ask mode, as "undo that" does.

A user will notice that "undo your last save" takes the save back at once, without a second question.

## What is wrong

In ask mode a line the user told goes only when they say so. "undo that" counts, "undo your last save" does not, although it says more clearly what is meant.
In experiment 381 all 6 sessions that ran the undo command after it were refused, and each asked again.

## The change (`variant.patch`: bash, PowerShell, their checks, one line in `docs/limits.md`)

The four wordings of row 153 count, and no others: "undo your last save", "undo the last save", "undo my last save" and "take back your last save". As with "undo that", a polite word may stand in front ("please", "ok", "no", "actually") and a stop or an exclamation mark behind. Capitals do not matter.

It is narrower than "undo that" in five ways:
- **Only the undo command without a number.** The note command and an edit by hand stay refused, so nothing but the latest save can go.
- **Only while the latest change is a save.** After the undo it no longer is, so one message never takes back two saves.
- **Only a message of fewer than 200 characters, with plain blanks.** The plugin reads a message up to 20,000 bytes of its row in the record, so of a longer one it cannot know the end. For the same reason nothing counts when that row was cut,
  because a large picture filled it or because it was not written to its end. A no-break, em or ideographic blank is no blank here, whatever language is set.
- **Only with a history that can be read to its end.** When `history.md` ends in the middle of the first line of its latest entry, that entry is skipped, and the save before it would pass for the latest.

**In parts.** Claude Code keeps a marked paste or a picture as a part of its own beside the typed words. Then the typed words count, because the user typed them. A marked paste alone, or inside the sentence, does not.
With a picture that fills the row (more than about 15 KB) your agent asks first.

**Compared with less:** the words could simply join the pattern of "undo that". That is one line shorter, but the same message would then speak for a second undo, and for a removal with the note command.

## Known before the count

**The first form took six wordings,** also "take back my last save" and "take back the last save". The row names four, so these two are refused now, and they stand among the messages that must stay refused.
What comes next was seen with six; the last paragraph is what was seen with four.

On Linux with bash, seeds 1 and 2 (504 and 844 cases): every condition held, but for 3 cases with seed 1. There the table of words in `probe.py` took a line break in the message for a blank.
The plugin asks first for such a message, as it does for "undo that" with a line break, and the table was corrected to that.
Three spoiled copies of the change were found: one that takes other words behind it (condition 3), one that takes back a second save (2), one that also speaks for the note command and a number (4).
The new checks: 9 of them fail without the change, none with it.
**The trial on GitHub's machines**, seeds 11 and 12 ([run](https://github.com/koenrohrer/self-improve/actions/runs/52906279639)): the plugin did the same on all five systems, and nothing got looser.
Seed 12 passed in all 5 jobs. Seed 11 failed in all 5 with one case, ", take back my last save": the table took it for one of the wordings, the plugin does not. A comma belongs behind a polite word, and the table says so now.
Then the table and the pattern of the change were compared alone on 7.5 million mixed messages: no difference. That says the two agree; what counts as the user's words is the list above.
In [every script check](https://github.com/koenrohrer/self-improve/actions/runs/52906272728) 66 of 68 jobs passed. `docs` failed over the changelog's number alone. `locks` could not read one new check, which is written in another way now; that job alone and the probe ran once more,
with seeds 13 and 14 ([run](https://github.com/koenrohrer/self-improve/actions/runs/52907652728)): all 11 jobs passed, `locks` included, with 6,440 cases and no difference beside the wordings. The plugin was the same in both rounds.

**With the four wordings, on 0.2.145 (63e644d8)**, seeds 21 and 22 ([run](https://github.com/koenrohrer/self-improve/actions/runs/52909150552)): all 14 jobs passed. 6,410 cases on the five systems, every condition held in each job.
The new checks passed on Linux, macOS and Windows, and so did `locks`. The table and the pattern agree on 3.8 million mixed messages. The probe now fails the first form with six wordings, under condition 3.
The other script checks have not run on 0.2.145 with the change; they run with the count.

**What the review found on 2026-12-31,** before the plan was on `main`: the form with four wordings took other blanks for blanks when a language was set (bash alone), took back the older save when the history was cut in its latest entry, and took the words for the whole message
when 25,000 blanks or dots and a "no" stood behind them (both scripts). None of the trials above had such a case, and "the whole message is looked at" was wrong here. All three are repaired in both scripts. While repairing them, one more of the kind was found: a "no" behind a large picture or in a row that is cut short.
`probe.py` has 169 more cases for these. On Linux, seed 30: 68 faults before the repairs, none after them. With one repair taken out at a time the probe fails, and of the checks in `dev/test_si.py` exactly the one that belongs to it.

Fourth trial, seeds 31 and 32 on all five systems, commit d3a0eff6, run 52929280742: 0 faults in 10 of 10 probe runs, and "own lines" passed on Linux, Mac and Windows. On all three, bash took 5 to 7 of the ten odd characters for a blank when a language was set, so those cases could show the fault
(on the two Linux machines not in German: that language is not installed there). PowerShell as it was before the repairs, seed 31: 38 faults in the probe, 26 with a cut history and 12 with long messages or parts.
The new Windows checks are in the part `alone`. Two earlier jobs ran the parts `both` and `locks` against the old PowerShell and saw nothing, which was a mistake of the trial. In `alone` (commit 6204aecc, run 52932022729) 657 of 658 passed with the repairs and 649 without, in 5.1 and in 7 alike.
The one that failed both times wants a machine without bash, which that job had not prepared. Some of the 8 fail because the one before them already took the save back; the probe shows the two faults apart. PowerShell never took an odd blank for a blank, so its check for that is a guard and failed nowhere.

**The second review, 2026-12-31, by the release thread, before the count.** On a Mac with bash 3.2: its own cases from the first review and some 30 new ones on pictures, cut rows and spoiled histories, and `probe.py` with seed 9254 (910 cases, no fault). No fault found that lets an undo through.
"Undo that" and "yes" did the same with and without the change in each of these cases. That a row was cut is noted for every message, but only the four wordings read it. The PowerShell part was read, and its trial runs on GitHub were looked at; there is no PowerShell on that Mac.
A sentence on large pictures comes into `docs/limits.md` at the release; the patch does not have it.

## The count

r is the plugin without the change, v with it. `probe.py` gives both the same message and command and compares the answer and the files. What a message is, says its own table of words, not the plugin's pattern.
`run.yml` is the workflow: seeds **3871, 3872 and 3873** on Ubuntu, macOS (bash 3.2) and Windows (Git Bash, PowerShell 5.1 and 7), 15 jobs. Trials take 1 to 99.
Beside it runs every script check with the change.

## Conditions, fixed beforehand

In every job:
1. **Taken back:** after each of the wordings `undo` takes the latest save back, and an older one stays. r refuses all of them.
2. **One save only:** the same command again after the same message is refused, and so is the first one when the latest change was an undo.
3. **Nothing else looser:** after every other message v answers and leaves the files exactly as r does. Among them are quoted and pasted text, questions, a no, and longer sentences that hold the words. One difference is enough to fail.
4. **Not another way:** with a number, by the note command or by hand, v changes nothing after the wordings.
5. **No error** from either plugin.
6. **Every script check** passes with the change on Linux, Mac and Windows. `docs` may fail over the number of checks in the changelog alone.

**What follows.** All hold: the patch goes into the next version. One fails: it stays out, and a second attempt is declared as one. Counted once, judged once, and no limit changes afterwards.
A job that GitHub itself ends without a verdict runs again whole, once, and that is told.

## What stays open

- A message that was typed and one that was pasted without any mark look the same in Claude Code's record. Whoever pastes exactly these words and nothing else has said them. It is the same with "undo that".
- "Undo that" itself is not changed. Run twice after one message, the undo command takes back two saves, today and with the change. With a history that is cut in its latest entry it takes back the save before it. And it takes other blanks for blanks when a language is set.
- When a history is cut exactly between two entries, nothing shows that one is missing. Then the save before it is the latest.
- A marked paste or a small picture sent alone after the words is no message to the plugin, so the words before it still count, for the one save. It is the same with "undo that". How a real record stores a lone paste is row 164 of the list.
- "Latest" counts over all projects and sessions, as for "undo that". The reply names what went, and "show the history of my notes" brings it back.
- "Undo your last save please", "undo last save", "take back the last save" and other languages still get the question first.

Not tested: a session with a model, and the real app.

## Result, 2026-12-31: passed

Counted once, on 4e085e52 with `variant.patch` and the workflow of `run.yml` (commit bf4aac9b on `koen/project-thread-b8l1nt`). No job was run again and no limit was changed.

| condition | result |
|---|---|
| 1. Taken back | held: 595 of 595, and r refused all 595 |
| 2. One save only | held: 0 faults in 15 jobs |
| 3. Nothing else looser | held: 0 differences in 10,025 cases |
| 4. Not another way | held: 0 faults in 1,530 cases |
| 5. No error | held: 0 in 15 jobs |
| 6. Every script check | held: 67 of 68 jobs; `docs` failed over the number of checks in the changelog alone (it says 1709, 1744 ran, and all 1744 passed) |

[The count](https://github.com/koenrohrer/self-improve/actions/runs/52934770904): seeds 3871 to 3873 on five systems, 15 of 15 jobs, 12,150 cases. 610 of the 810 cases in a job are the same everywhere; the seed makes the other 200.
[The script checks](https://github.com/koenrohrer/self-improve/actions/runs/52934779246): the Windows part `alone`, this time with bash taken away first, passed 658 of 658 in PowerShell 5.1 and in 7.

So the patch goes into the next version. The number in the changelog has to become what the tests run then.

**Not tested:** a session with a model, so whether Claude runs the undo command without a number after these words, and how often; a real record with a picture or a lone paste (row 164), because the records here are made up; a German Linux, because that language is not installed on GitHub's machine.

**The second count,** by the release thread from GitHub's own log: the same numbers in all 15 jobs, 12,150 cases, 595 of 595 taken back, no fault. The counted commit is `main` at 4e085e52 with the patch and the workflow file, and nothing else. Released in 0.2.146 as it was counted.
