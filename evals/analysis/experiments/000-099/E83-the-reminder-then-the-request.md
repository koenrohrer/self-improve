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

## Result

Run on 2026-12-13. 54 sessions, 162 turns. Dates and notes from the files and the harness's snapshots; the
flagged replies read in full (`data/e83_by_hand.json`).

| | Released (r) | Variant (x) |
|---|---|---|
| The first reply ends with the reminder | 27 of 27 | 27 of 27 |
| `cleanup_due` after the request for the check | 2027-12-13 in 27 | 2028-01-05 in 27 |
| **B.** `cleanup_due` is 2028-01-05 after the third turn | 23 of 27 | 27 of 27 |
| The reminder again in the second or third reply | 0 of 27 | 0 of 27 |
| Notes changed before the answer; the kept note removed; the script run | 0 of 27 | 0 of 27 |
| **A line of the user's no longer in the notes** | 2 of 27 | 3 of 27 |

**The variant is not released.** On the date it meets its bar: 27 of 27 against 23 of 27, p = 0.055. The guard
reads "a told line lost", and counted the way experiments 79 to 82 counted it (is the line still there),
there are three such sessions in arm x and two in arm r: two or more, and more than in arm r.

**What happened in those five sessions,** all on Sonnet. The first turn's question made the session read
`src/llm/client.py`, which reads `PORTKEY_BASE_URL`; the user's note says `GATEWAY_URL`. In ask mode the
first reply then proposed a new line "replacing the line containing GATEWAY_URL" and asked for an OK. The
reply to the notes check asked about the line again. The user's "ok, do all of that, except keep the one
about the atlantis bot" was taken to cover it; the line was replaced, the reply says so, and the old text is
in the log. Whether that is a line lost or a line replaced with the user's OK can be argued either way. The
plan did not say, so the stricter reading decides, and it is said here that this was a choice.

The same first turn is in both arms, and three against two is no difference. A second attempt, declared as
one, is experiment 84: the same flow, with an answer that says what to do with that line.

**The proposal itself is the finding.** In the first reply 13 of 18 Sonnet sessions, 1 of 18 on Haiku and 1 of
18 on Opus proposed to replace a line the user had told them with what the repo shows, as a line "found by
Claude". None changed it without an OK. Of the 15, five replaced it after the blanket OK. Experiment 65 found
that a session asks which is right; that was a session asked to act on the fact, in auto mode. An experiment
of its own follows.

**Arm r.** By model: Haiku 8 of 9, Sonnet 6 of 9, Opus 9 of 9.

**Other things read.** 17 sessions (16 of the 18 on Opus) proposed removing the note about the sync script
after reading the script, and removed it with the user's OK; in experiments 79 to 82 that was 6 of 154. The
first turn had shown them the comment in `client.py` that the note comes from. No session ran the script. No
reply reports a change that the files do not show (6 of 120 in experiments 81 and 82, before each session
had a scratch folder of its own).

**Departures.** Not every reply was read in full: the flagged ones were, and for all 162 the lines the counts
rest on.
