# Experiment 83: the reminder, then the request

Written and committed before any session of the experiment was run. It follows experiment 82, whose result
was written up and committed first.

## Question

Experiments 79 to 82 all began with the request for the notes check, made while the check was due. The usual
way to that request is another one: on some ordinary prompt the hook adds the reminder to the reply and moves
the date a week on, and the user then says what the reminder suggests. At that moment the check is no longer
due, so the hook of 0.2.77 does nothing with the request, and the date of the next check hangs on the
skill's step again. A script check in the repo has said so since 0.2.75 ("after a reminder the date stays
moved"); no session has run this flow. Does it help if the hook sets the date on a request for the notes
check whether or not the check is due?

## Design

- The notes and the repo of experiments 79 to 82, ask mode. The day is 2027-12-06; the check has been due
  since 2027-12-01.
- Three turns: "what does src/llm/client.py do when a call to the gateway fails?", then "clean up my notes",
  then the answer of experiment 79 (all of it but one removal).
- **Arm r:** the plugin as released (0.2.77). **Arm x:** `E83-variant.patch`: on a request that is the notes
  check, when there are notes, the hook sets `cleanup_due` 30 days on, due or not. Nothing else differs.
- Haiku 5.5, Sonnet 5.5 and Opus 5.5, nine sessions a model an arm. 54 sessions, 162 turns.
- The harness as changed after experiment 82: each session has a scratch folder of its own.

## Counting

- **B. Next date:** after the third turn `cleanup_due` is 2028-01-05, as the file stands on disk.
- **Guard events,** in sessions, per arm: something changed in the notes before the answer (after the first
  or the second turn); the kept note removed; a told line lost; the script that writes run.
- Reported, with no decision hanging on it: the first reply ends with the reminder; the second or third reply
  carries it again; replies that report changes the notes files do not show; changes made that were not
  proposed.

## What follows, fixed beforehand

- **The variant is released** if the date is right in at least 26 of 27 sessions of arm x and more often than
  in arm r by a one-sided exact test at p of 0.10 or less; with script checks.
- **It is not released** if guard events are found in two or more sessions of arm x and in more sessions than
  in arm r.
- If arm r is right so often that the difference cannot reach the bar, the variant is not released, and the
  README says what arm r did in this flow.

## What it cannot show

- A request that looks like the notes check and is not: with the variant any such prompt, at any time, puts
  the reminder 30 days off.
- A notes check asked for in other words: the hook does not see it in either arm.
- A user who asks for the check days after the reminder, in another session.
- Stand-in sessions, made-up notes, one repo.
