# Experiment 360: the reply says when a corrected note leaves the other computers (row 96)

With sync on, a note that is corrected into something sync does not share (over 4,000 characters, an `@` in front of a path, a sign that cannot be seen, a secret while the guard is off) goes on the user's other computers. The new wording stays on the first one. So far nothing says so.

## What changes

`variant.patch` and `checks.patch`, on the released 0.2.139 at `4e614fbd7d873ed7a32e76cfb76b615ba7daf72c`. When a correction, an undo or an edit from the notes page puts a wording that sync does not share in the place of one that it does share, the reply has one more sentence: "Say so in one sentence: sync is on, and the old line goes from the user's other computers too, but the new one stays on this one, because it <reason>. Worded without that, it gets there." With sync off, or for a repo's own note, nothing is said. The rule for what is shared is the one sync itself uses; it moved from `lib/sync.sh` to `lib/note.sh`, so that both ask the same code.

PowerShell has no sync, so nothing changes there.

## Compared with the larger repair

The old line could stay on the other computers instead. That is not built, for three reasons:

- **It would be a line the user has just corrected.** The other computers would go on using what is known to be wrong, without a word there.
- **It needs a new kind of entry in the shared files** ("changed, but the new form is held back"). Computers with an older version do not know it.
- **The old line could come back** to the first computer as a conflict, once somebody touches it elsewhere.

The sentence is about 20 lines of shell, loses nothing more than today, and names the step that brings the note to the other computers. No sessions are needed to run it; whether Claude passes it on stays open (below).

## Seen before the plan

- **On GitHub's machines,** run 51976246397, commit acea58a0, seeds 36091 and 36092, on Windows (Git Bash), macOS and Linux: conditions 1 to 6 held in all six jobs. Without the change 14 to 29 notes per job went from the second computer without a word. A correction took 0.99 to 1.01 times as long. With seed 36092 condition 7 failed on all three systems: no correction with sync off that sync would not share was drawn. The probe now begins each series with one of every kind.
- **The corrected probe on GitHub's machines,** run 51985290899, seeds 36093 and 36094, on the join `a16e4c12`, whose plugin the release was planned with, without 361: all conditions held in all six jobs, on Windows (Git Bash), macOS and Linux. 13 to 33 notes per job went from the second computer without a word before the change. A correction took 1.00 to 1.02 times as long.
- **The first form of the change** looked at each new wording for secrets a second time, which made a correction 9% slower. It now does so only when the guard is off.
- **Script checks,** run 51976246407 on the same commit: 65 of 66 jobs, only the changelog's number is open. Of the ten new checks in `dev/test_sync.py` six fail without the change; that was tried on Linux.
- That run was on the join before the release, `c6e526a1`, together with the first form of 361. The base is the released commit now, and 361 has a run of its own.

## The count

`run.yml` in this folder, once, on `koen/project-thread-9hm9ru`. b is the base, v is b with `variant.patch`; the run first checks that v is what lies on the branch. `probe.py` of this folder runs with seeds 36001 and 36002 on Windows (Git Bash), macOS and Linux. Two made-up computers sync through a folder. In each series random commands run on the first one, in b and in v from the same files, and what happened on the second is read from its notes files, not from the script. The script checks run beside it on the same commit, every job of `checks.yml`, copied to `checks-360.yml` for that push.

## What follows, fixed beforehand

It passes when all of these hold on every system and with every seed. `probe.py` judges 1 to 7.

1. v: with both computers in step before the command, the reply has the sentence exactly when the second computer had the old line and ends with neither the old nor the new one; and it gives the right reason.
2. b: the same commands take notes from the second computer without a word.
3. Everything else is the same in b and v: the reply without the sentence, and every byte on the first computer outside of the sync's own folder.
4. Not in step before: no corrected note goes from the second computer without the sentence since the two last were in step.
5. Sync off, or a repo's own note: never the sentence.
6. A correction with sync on takes at most 1.10 times as long in v, by the median of 40 pairs (16 on Windows), b first and v first by turns.
7. Enough was seen: at least 8 notes lost, one of them by an undo, each of the four reasons, 8 corrections that are shared, 5 commands out of step, a repo's note and one with sync off. If only this fails, the run counts for nothing, and a new seed needs a new plan.
8. Every job of the script checks passes, except `docs`, which may fail by the number of checks in the changelog only. A crash of Git Bash itself (row 104) is excused once: only when a failed check of `test_sync.py` prints `no answer, exit code 2147483652`. That job is run again whole, once, and then has to pass.

If one fails, 360 is not released and row 96 stays a named limit. It is judged once. A job that GitHub ends for a reason of its own is run again with the same seed.

**Then once more on the joined commit.** The parts change the same places: that of 360 in `history.sh` does not go in on top of 364 by itself. So the joined code is not what was counted. Before a release the probes of 360, 361 and 364, as far as each passed its count, and every script check run once more on the joined commit, with new seeds that are written down before, the same limits, and as b the joined commit without the part looked at. A part that fails there stays out, and what is left is joined and run again.

When it passes, `limits.patch` goes with it.

## Not tested, and what stays open

- Whether Claude passes the sentence on: no model takes part.
- In ask mode the sentence comes only after the user's yes: it stands in the reply to the save, not in the question before it. An undo of that save brings the old line back everywhere.
- A line changed in the file itself, by hand, still goes on the other computers without a word, and so does one that is removed and then saved anew. Both stand in `docs/limits.md`.
- The sentence goes by what sync may share. If the old line had not reached another computer yet, or its file is one that sync leaves alone (a capital in its name), it says too much.
- The probe syncs through a folder, not through git. What is shared is decided before that.
- Edits from the notes page are in the script checks, not in the probe.
- A user's own Windows computer.

## Result

**Passed, all eight conditions,** counted once on 2026-12-28 at `35477dec`, runs 52327034361 (`probe.py`) and 52327034001 (script checks). Nothing was run again.

| Each seed on its own machine | notes that went from the second computer | told by b | told by v, with the right reason | time of a correction in v |
|---|---|---|---|---|
| Linux, 36001 and 36002 | 30, 25 | 0 | 30, 25 | 1.01, 1.01 |
| macOS, 36001 and 36002 | 30, 25 | 0 | 30, 25 | 1.03, 0.98 |
| Windows (Git Bash), 36001 and 36002 | 16, 12 | 0 | 16, 12 | 0.99, 1.02 |

- The commands are the same for one seed on Linux and macOS, so the 138 notes are not 138 different cases. Windows runs half of the series.
- The sentence never came where it is wrong: not for the 16 to 33 shared corrections of each job, not with sync off, not for a repo's own note. All other bytes and replies were the same in b and v.
- Out of step before the command, 2 to 6 notes per job went from the second computer, none without the sentence.
- The script checks: all 66 jobs passed, `docs` among them, and the crash of Git Bash did not come.

In the plugin since 0.2.140. The run on the joined commit passed too, all conditions in all six jobs ([run 52349848319](https://github.com/koenrohrer/self-improve/actions/runs/52349848319)). Not shown: what the section above names.
