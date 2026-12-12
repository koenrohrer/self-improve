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
