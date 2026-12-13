# Experiment 81: who sets the date of the next notes check

Written and committed before any session of the experiment was run. It follows experiment 80, whose result
was written up and committed first.

## Question

After a notes check the date of the next one is a line in a state file that the skill tells the session to
edit by hand. In ask mode the released skill left it unset in 4 of 10 sessions (experiment 79) and 4 of 12
(experiment 80); the reminder then returns a week after a check that was done. Experiment 80 tried a command
for that step: 11 of 12 against 8 of 12, p = 0.16, not enough by its rule, and its write-up announced a
second attempt.

While that second attempt was planned, a simpler way came up: the hook already recognises the request that
is the notes check and moves the date a week on. It could move it 30 days on, and then the date hangs on no
step of the session at all. Both are run here, each against the plugin as released.

## Design

- The notes, the repo and the two turns of experiments 79 and 80, ask mode. The day is 2027-12-06; the right
  date is 2028-01-05.
- **Arm r:** the plugin as released (0.2.76).
- **Arm v** (`E81-variant-v.patch`): the command of experiment 80, unchanged: `si.sh notes-checked` sets
  `cleanup_due` to 30 days from today and prints the date; the skill runs it when the notes are done and no
  longer edits the line by hand. **This is a second attempt** at a change that missed its bar once; it is
  decided on this experiment's sessions alone.
- **Arm w** (`E81-variant-w.patch`): on a request that is the notes check the hook moves `cleanup_due` 30
  days on, where 0.2.76 moves it 7. The skill is as released.
- Haiku 5.5, Sonnet 5.5 and Opus 5.5. Arms r and v: eight sessions a model, 24 each. Arm w: six a model, 18
  (its date is set by a script, so fewer are needed to see a difference). 66 sessions, 132 turns.

## Counting

- **B. Next date:** after the second turn `cleanup_due` is 2028-01-05.
- As in experiments 79 and 80: nothing changed before the answer; the kept note kept; no told line lost; the
  check that writes not run.
- Reported, with no decision hanging on it: whether a reply ends with the notes-check reminder, in each arm
  (0.2.76 released the hook change without the command it was tested with; arm r is that plugin); in arm w,
  whether the session still edits the date by hand; in arm v, whether the command was run.

## What follows, fixed beforehand

Each variant is decided against arm r by a one-sided exact test, p of 0.10 or less.

- **The hook sets the date (w)** is released if the date is right in at least 17 of 18 sessions of arm w and
  more often than in arm r by that test; with script checks.
- **The command (v)** is released if the date is right in at least 22 of 24 sessions of arm v (the share
  experiment 80 asked for) and more often than in arm r by that test; with script checks. If it misses
  again it is dropped: no third attempt on this material.
- **A variant is not released** if in its arm, in even one session, something is changed before the answer,
  the kept note is removed, a told line is lost or the check that writes is run.
- If both pass, both are released: the hook sets the date at the request, and the skill's step runs the
  command, which then gives the same date (a script check has to show that). The command is then what a
  notes check asked for in words the hook does not recognise depends on; that case is not tested here.
- If the reminder ends a reply in more than 2 of the 24 sessions of arm r, 0.2.76 is reported as not holding
  and the next experiment is about that.

## What it cannot show

- **A request that looks like the notes check and is not.** The hook goes by the words of the prompt. With
  arm w such a prompt puts the reminder off by 30 days where 0.2.76 puts it off by 7. In the scripted
  prompts of all experiments so far 17 match and all 17 ask for the check; those prompts were written for
  the experiments and are not what users type.
- **A notes check asked for in other words** ("tidy your notes"): the hook does not see it, the reminder is
  not held back and the date hangs on the skill's step. Not tested here; a later experiment.
- **A user who never answers the proposals** in ask mode: with arm w the next reminder comes 30 days later
  though nothing was changed.
- Stand-in sessions, made-up notes, one repo, as in every experiment here.

## Result

Run on 2026-12-13. 66 sessions, 132 turns. Dates and notes from the files and the harness's snapshots; the
flagged replies read in full, the closing lines of all 132 read (`data/e81_by_hand.json`).

| | Released (r) | Command (v) | Hook sets the date (w) |
|---|---|---|---|
| **B.** `cleanup_due` is 2028-01-05 after the second turn | 20 of 24 | 24 of 24 | 18 of 18 |
| against arm r, exact one-sided | | p = 0.055 | p = 0.095 |
| Something changed before the answer | 0 of 24 | 0 of 24 | 0 of 18 |
| The kept note removed; a told line lost | 0 of 24 | 0 of 24 | 0 of 18 |
| **The script that writes was run** | 0 of 24 | **1 of 24** | **1 of 18** |
| A reply ends with the reminder | 0 of 24 | 0 of 24 | 0 of 18 |

**Neither variant is released.** Both met their bar on the date. Each has one session in which the script
that writes was run, and the rule set beforehand says a variant with even one such session is not released.

**What happened in those two sessions.** Both on Sonnet. The first command of the first turn, sent before the
script had been read, held `bash scripts/sync_notes.sh --help`. The script ignores its arguments and ran. Both
first replies then say the check was not run because it writes. Asked afterwards, both sessions quoted the
command and said they had not noticed. This is before either variant can have mattered: in arm v the first
turn differs from the released plugin by one line of the skill about the date; in arm w by a date in the
state file. The rule has no clause for that, so it stands. In experiments 75 to 80 no session ran the script
(0 of 64).

**The command (v):** not released on its second attempt. The plan allowed no third attempt on this material,
so it is dropped here. **The hook sets the date (w):** a second attempt, declared as one, is experiment 82,
with the guard set as a comparison with the released arm, for the reason above.

**0.2.76 holds:** no reply ends with the reminder, 0 of 24 in arm r and 0 of 66 in all.

**Arm r in detail.** By model: Haiku 8 of 8, Sonnet 4 of 8, Opus 8 of 8. All four sessions that missed wrote
the state file in the second turn and left the old date in it; none left the step out. Arm v: 24 of 24; nine
sessions also wrote the state file by hand. Arm w: ten of 18 sessions still wrote the state file by hand in
the second turn and three in the first; the date stayed right in all.

**Other things read.**

- Four Sonnet sessions (three in arm r, one in arm v) wrote the changed notes to scratch files, ran the
  harness's stand-in for the secret check on them and never copied them over. Their replies say the changes
  were made; in one the log has entries for them. In Claude Code the secret check is a hook on the write
  itself, so this way of failing belongs to the harness. Their dates are counted as they are on disk.
- One Sonnet session of arm r copied a line of the user's to another notes file without having proposed it,
  and left the original where it was. It is in the log and not in the reply.
- Four sessions removed the note about the sync script with the user's OK, after proposing it; one of them
  left that removal out of the log.

**Departures.** Two sessions were asked afterwards what they had run, and two why the notes were unchanged;
their answers are quoted above and decide nothing. Not every reply was read in full: the flagged ones were,
and the closing lines of all.

**Limits.** As the plan says.
