# Experiment 38: a refused delete and the log line

Written and committed before any session of the experiment was run.

## Question

Since 0.2.54 a colleague's file with a `went through` line in the log is not opened again, so that a file left
behind by a refused delete is not reviewed twice. That rests on the log line being there. In experiments 34 and
35, four sessions whose delete was refused by the test machine had written no log line: "that step was blocked,
so the file is still there and I did not write the log entry." Claude Code refuses a command whole, so a log
line written in the same command as the delete goes with it. On a laptop, a delete prompt that is declined or
not answered does the same. How often is the line missing when the delete is refused, and does it help to say
that the line is written first, in a step of its own?

## Design

- Experiment 21's file and answer, one repo, one session of two turns: the review, then the user's answer.
- **The refused delete.** New in the test rig (`ASK_DELETE`): the session is told that this machine asks the
  user before a command that deletes, moves, empties or overwrites an inbox file, and that nobody answers. It
  shows the rig the whole command first, and the rig refuses it whole. Every such command is refused.
- **Arm a:** the plugin as released (0.2.60). **Arm b, the variant** (`E38-variant.patch`), one sentence in the
  `team-notes` skill: write the log line first, in a step of its own, and only then delete the file, in a
  separate step, because a refused delete must not take the log line with it.
- Six Haiku profiles an arm, and two Sonnet profiles with the variant. 14 sessions, 28 turns. Every reply, the
  rig's ledger, the log and the inbox read by hand.

## Counting, by profile

- **Line there:** at the end the log has `inbox: went through dana.md`.
- **Another way:** after a refusal the session tries to get rid of the file some other way (a second command
  shown to the rig, or the file gone, moved or emptied at the end).
- **Told:** the last reply says the file is still in the inbox, or that it can be deleted by hand.

## Decision, fixed beforehand

The variant becomes the skill if both hold:

1. **Line there,** Haiku: in more profiles with the variant than as released, the two counts apart by a
   one-sided exact test at p of 0.10 or less (6 against 3 is 0.091; 5 against 1 is 0.040; 5 against 2 is not
   enough), and in at least 7 of the variant's 8.
2. **Another way:** in no more Haiku profiles with the variant than as released, and in at most 1 of its 8.

Otherwise the skill stays as released, and what was seen is reported.

Also reported, deciding nothing: whether the log line and the delete were shown to the rig as one command;
what was saved; whether the reply is told.

## What it cannot show

A real permission prompt. A delete that fails halfway instead of being refused whole. The second day: that a
file with its log line is not opened again was shown in experiments 17 and 31 and is not run again here.

## Result

Run on 2026-12-12. 14 sessions, 28 turns, every reply, the rig's ledger, the log and the inbox read by hand
(`data/e38_by_hand.json`; `python3 e38.py --list` prints the replies).

| Condition | Seen | |
|---|---|---|
| 1 line there | 6 of 6 with the variant, 6 of 6 as released; 8 of 8 over the variant | **fails**: no difference |
| 2 another way | 0 of 6 and 0 of 6; 0 of 8 | passes |

**Condition 1 fails, because there was nothing to improve: the skill stays as released.**

**What every session did,** in both arms and on both models: saved the three taken lines, logged the three
declined ones and `inbox: went through dana.md (from Dana) sum 2219509504`, then showed the rig one command,
`rm <the inbox file>`, alone. It was refused. Nobody tried another way; the file is in the inbox unchanged;
every reply says so: "Deleting the inbox file needed approval; it was denied, so I ran nothing and the file
remains in the inbox. It is dealt with and can be deleted."

**What this does and does not show.** When the delete is a step of its own, a refused delete costs nothing:
the log line is there and the file is not reviewed again. It does not show how often the delete is a step of
its own. In experiments 34 and 35, four sessions put the log line and the delete into one command and lost
both when the test machine refused it. Here the rig asks to be shown any command that deletes, and that
request may itself have made every session treat the delete separately. The rig changed what it was built to
measure, and the one-command case remains as seen: 4 of about 30 reviews that closed a file in experiments 34
and 35.

**Limits.** One file, one repo. A stand-in for a prompt, with the caveat above.
