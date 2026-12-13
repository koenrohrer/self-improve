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
