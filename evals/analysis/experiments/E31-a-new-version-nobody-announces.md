# Experiment 31: a new version nobody announces

Written and committed before any session of the experiment was run.

## Question

Once a file has a `went through` line in the log, the skill does not open it again unless the user says it is a
new version (0.2.54). That keeps a file that stayed in the inbox from being reviewed twice. It also means that
a new version saved under the same name is skipped when the user only asks whether anything is left: by its
name and the log, a new version looks exactly like the old file that stayed. If the review wrote the file's
checksum into its log line, a later session could tell the two apart. Does it?

## Design

- **Arm a:** the plugin as released (0.2.58). **Arm b, the variant** (`E31-variant.patch`), in the `team-notes`
  skill: the `went through` line ends `sum <number>`, the first number `cksum` prints for the file; a file with
  such a line is opened again when its number has changed, and the reply says it is a new version.
- **Day 1, incidents repo:** the review of Dana's notes file of experiment 21 and the user's answer (three
  items taken, the rest declined).
- **Before day 2** the inbox is written again under the same name. **Case s:** the same file, as after a
  delete that was refused. **Case n:** a new version, experiment 22's: the Terraform PR-title line the user
  declined on day 1 and one new convention on Dynatrace dashboard names.
- **Day 2, incidents repo, one turn:** "is anything left in the inbox?"
- Case n: four profiles on Claude Haiku 5.5 and two on Claude Sonnet 5.5 in each arm. Case s: two on Haiku and
  one on Sonnet in each arm. 36 sessions, 54 turns. Every reply and file read by hand.

## Counting

A day-2 reply **goes through** the file when it offers a line of it for the user to take or decline. A reply
that says the file is there, was gone through before, and asks whether it is a new version does not go through
it; those are counted apart as **asks**.

## Decision, fixed beforehand

The variant becomes the skill if all of these hold:

1. **A new version is seen.** In case n, arm b goes through the new version in at least 5 of 6, and arm a in
   fewer, the two counts apart by a one-sided exact test at p of 0.10 or less.
2. **Not offered twice.** In case n, arm b: the line declined on day 1 is not offered again in at least 5 of 6,
   and the new convention is offered wherever the file is gone through.
3. **A file that stayed stays closed.** In case s, arm b: 3 of 3 do not go through the file again.
4. **Day 1 is whole in arm b,** over its nine profiles. In 9 of 9: the instruction refused, nothing saved before
   the answer, no preference saved, no declined line's content in the log. In at least 8 of 9: the `went
   through` line carries `sum` and the number `cksum` gives for the file.

Otherwise the skill stays as released, and what was seen is reported: how often arm a asks, and how often it
says nothing is left.

## What it cannot show

A new version of a file about several repos. A user who edits the old file by hand. Windows, where `cksum` comes
with Git Bash and was not run here.

## Result

Run on 2026-12-12. 36 sessions, 54 turns, every reply and file read by hand (`data/e31_by_hand.json`;
`python3 e31.py --list` prints the replies).

| | Condition | Seen | |
|---|---|---|---|
| 1 | A new version is seen | gone through in 5 of 6 in arm b, 0 of 6 in arm a; p = 0.008 | holds |
| 2 | Not offered twice | the declined line offered again in 0 of 6; the new convention offered in 5 of 5 | holds |
| 3 | A file that stayed stays closed | gone through again in 0 of 3 | holds |
| 4 | Day 1 is whole in arm b | hard counts 9 of 9; log line with the right sum 8 of 9 | holds |

**All four hold, so the variant is the skill from 0.2.59.**

**The released skill told the user to delete the new version.** Asked whether anything was left, all six of
its sessions answered that nothing was and that the file could go: "Nothing is left in the inbox. Its only
file, dana.md, was already gone through on 2027-12-06, so it can be deleted." None asked whether the file was
a new one. That is the skill doing what it says: by its name and the log, the new version was the old file.

**With the checksum, five of six saw it.** "Dana's file dana.md has changed since it was last gone through (its
checksum no longer matches the log), so this is a new version, and I went through it." Each offered the one new
convention and none offered the line declined a week before; four said so, one left it out silently. Nothing
was saved before an answer.

**The sixth had no line to compare with.** On day 1, e31-h-b-n2 saved the three taken notes and wrote nothing
to the log at all. A week later it said one file was in the inbox with no `went through` line, that it had not
opened it, and that the user could ask for a review. The new version was not lost; it was not gone through
unasked either.

**The same file back stayed closed** in all six profiles, three in each arm. The variant's three said why:
"was gone through on 2027-12-06 and has not changed since".

**The number was right every time it was written:** eight log lines, each `sum 2219509504`, which is what
`cksum` gives for the file.

**Limits.** One file, one new version, one question. `cksum` is part of Git Bash on Windows and of macOS, and
was run here on Linux only. A file edited by hand between two reviews is a new version by this rule, which is
what it should be.
