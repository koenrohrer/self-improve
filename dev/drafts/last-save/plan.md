# Experiment 387: "undo your last save" is the user's yes in ask mode (row 153)

Written down before the count. For row 153 of `dev/IMPROVEMENTS.md` and for nothing else. By script, with made-up notes in a made-up home folder; no session with a model.
The owner allowed this loosening on 2026-12-31: "undo your last save" counts as their yes in ask mode, as "undo that" does.

A user will notice that "undo your last save" takes the save back at once, without a second question.

## What is wrong

In ask mode a line the user told goes only when they say so. "undo that" counts, "undo your last save" does not, although it says more clearly what is meant.
In experiment 381 all 6 sessions that ran the undo command after it were refused, and each asked again.

## The change (`variant.patch`: bash, PowerShell, their checks, one line in `docs/limits.md`)

The four wordings of row 153 count, and no others: "undo your last save", "undo the last save", "undo my last save" and "take back your last save". As with "undo that", a polite word may stand in front ("please", "ok", "no", "actually") and a stop or an exclamation mark behind. Capitals do not matter.

It is narrower than "undo that" in three ways:
- **Only the undo command without a number.** The note command and an edit by hand stay refused, so nothing but the latest save can go.
- **Only while the latest change is a save.** After the undo it no longer is, so one message never takes back two saves.
- **The whole message is looked at,** not its first 2,000 letters.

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
- "Undo that" itself is not changed: run twice after one message, the undo command takes back two saves, today and with the change.
- "Latest" counts over all projects and sessions, as for "undo that". The reply names what went, and "show the history of my notes" brings it back.
- "Undo your last save please", "undo last save", "take back the last save" and other languages still get the question first.

Not tested: a session with a model, and the real app.
