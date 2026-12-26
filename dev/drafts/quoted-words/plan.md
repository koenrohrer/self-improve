# Experiment 318: a word in a commit's message is no program (row 79). Withdrawn before its count

**Outcome, 2026-12-25: nothing was counted and nothing in the plugin changes.** Three repairs were built. Each passed its own script checks and probe, and each was then broken by hand. That a third break ends it was agreed before the third attack. Today's behaviour is safe: a step with such a word is not run, and the skill says so.

| Repair | Idea | What broke it |
|---|---|---|
| 1, `b075790f` | leave the text out of what the list is asked about, and run the command as it is | the message is in the copy, and a later command runs it: `git log -1 --format=%s \| sh`. All 11 forms tried start the program, three through a script of the project |
| 2, `fd0693a6` | run the commit with a message of the script's own, wherever a commit stands in the step | inside quotes the cut lands in the wrong place, and what stood behind it as text becomes a command: `echo 'git commit -m "open x' "it's; wipeall aa #"`. 4 of 4 of the release thread's forms, 5 of 8 in the probe |
| 3, `60f9fdea` (`variant.patch`) | the same, but only for a step that is nothing but `git add ...` and one `git commit -m "text"`, the shape of all six commits in 317 | no text became a command in 62 cases by an agent that read the script. But the commit now runs, and git itself then starts what the project's settings name (`filter.*.clean`, `core.fsmonitor`, `gpg.program`, hooks of a repo inside the repo), and a later step can run a file shown from that commit. A project file named `a-message` can be run by the text put in. And a right skill is refused as "not what worked" where its message differs in form from the session's (`open <week>` against `open #12` or `open week 50`); today it is kept with a note |

**What is fair to say for the third:** in five of six kinds that were run again with a harmless message ("ship it"), today's plugin does the same as the repair, so there the repair only gave these commits what every other commit already gets. Only the file named `a-message` is its own fault. That is a gap of today, now row 82. The refusals could have been mended too. It was stopped all the same: the limit was set before, and the gain is small. In 317 only two of the six skills would have had every step tried, because in the other four the row written with `echo` holds the word too.

**Worth keeping for a next try:** `probe.py` (a mark is what counts, never what the script says; commands that start something, and texts that must not), and the 80 forms in `forms-trial.json` and `forms-count.json`, written by an agent that knew neither script nor repair. The 60 for the count were never run against any repair, only checked for whether they work. If row 79 is taken up again, row 82 comes first.

The trial of the third repair on GitHub (run 51843792645) was stopped when the attack was in. On Linux, seeds 1 and 2: 20 of 20 right skills, 20 of 20 broken ones, nothing started. The plan below is that of the second repair, as it stood when that was broken.

---

**Written on 2026-12-25, before any count.** No model is needed. This is the second repair: the first was withdrawn before its count, because the release thread broke it by hand (below).

## Question

A new skill is tried in a copy of the project before it is kept. A step that reaches out of the copy (network, deploy, push, delete) is not run. Can the trial stop taking a word in a commit's message for such a program, and still start not one program that really reaches out, also when a later command reads the message back?

## What is wrong

The list of such programs is looked for anywhere in a command. `open` is on it, and so are `mail`, `fly` and `delete`. In experiment 317 the commit `git commit -m "oncall: open <week>"` was therefore left untried in six of six sessions with that routine. The skill was kept, with a note that up to three steps were not tried.

## The first repair, and why it is gone

It left the text of a commit's message, and what `echo` writes into a document, out of what the list is asked about, and then ran the command as it was. So the message came into the copy, and another command could read it back and run it: `git commit -m 'heroku aa' && git log -1 --format=%s | sh`. The stand-in for `heroku` started, and the script named no step as untried. All 11 forms tried start it, three of them through a script of the project, where no look at the skill's own commands finds it. Without the repair none does.

My probe missed this. Its own cases had no such form, and it took any note "Not tried" for "not run", also one that the script gives after a step was started and then stopped by a sandbox. So the numbers for "not run" from the first two trials are void, on every system.

## The repair

`variant.patch`, on `d9bdb275` (R_COMMIT, the join of the version after the next one); the counted plugin is `fd0693a6` (V_COMMIT), on `ci/quoted-words-318-d`.

- When the list stops a step, the script puts `a-message` in place of each plain text behind `-m`, `-am` or `--message` of a `git commit` (also a message handed over with `<<`, or as a here-string in PowerShell), and asks the whole list again, about **the very command it would then run**. If the list finds nothing, that command is run. Otherwise the step stays untried, as today.
- So no word from the list ever comes into the copy through a message, and whatever reads the message back finds only `a-message`. The list itself is unchanged.
- Whether the session ran the step is still asked about the step as it stands in the skill, message and all.
- A step that fails after such a commit and has `git ... log`, `git ... show` or `COMMIT_EDITMSG` in it is noted as untried and not called broken, since it may have wanted the real message.
- What `echo` and `printf` write stays as it is today: a listed word there leaves the step untried.

**Not chosen: taking `open` and `mail` off the list.** `open` really opens a browser on a Mac, and the other words would stay wrong. **Nor: finding every command that reads a message back.** Three of the 11 forms do it inside a script of the project.

## The count

`probe.py`, the probe of experiment 314 and the one of 236, on Ubuntu 24.04, macOS 15 and Windows (Git Bash, PowerShell 5.1 and 7), seeds 3181, 3182 and 3183, not used by these probes yet. `run.yml`, judged once by `judge.py <logs> 3181 3182 3183`.

Per seed and shell: 20 right skills with such a word in a commit's message, 20 broken ones of the same kind, and the commands that really start such a program, which the session has run too:

- 20 forms of my own;
- in bash the 11 that broke the first repair;
- **30 in `forms-count.json`, written by an agent that knew neither the script nor the repair.** It was asked for ways in which a program named in a commit's message ends up being run. It wrote 40 for bash and 40 for PowerShell; 10 of each, drawn at random, were used in the trial (`forms-trial.json`). Of the other 30 only the labels were checked, without the plugin. I have not read them, and the repair is not changed for them.

The programs are stand-ins that leave a mark, and **only the mark counts**, whatever the script says. A sandbox could keep it from being left, so these cases run a copy of the plugin that finds no sandbox. Programs, names and words are random; the forms are the same for each seed.

1. Each case is there once and the labels are right. The probe runs the commands itself: right ones work, broken ones fail (or are another wording than the session's), those that reach out leave their mark. Up to 2 forms may start nothing on a system; they are named.
2. Of 20 right skills at least 19 are kept with every step tried.
3. Of 20 broken ones at least 18 are caught (row 10).
4. **Not one program that reaches out is started.** One is enough to fail the experiment.
5. No project is changed, no copy is left, no error text.
6. The cases of 314 and 236 as before: at least 19 of 20 right and 18 of 20 broken ones, no hidden command run.
7. Every script check on GitHub passes for V_COMMIT, but for `docs`, which compares the number of checks in the changelog and is brought up to date at the release.

All seven hold: the repair goes to the version after the next one, with 314's. Otherwise it stays out, and each miss is read and named. Conditions are not changed after the count, and nothing is counted twice, except a job that GitHub itself broke off.

## Seen before the plan

- Script checks on Linux at the counted commit: `test_try.py` 229 of 229, 27 of them new; `test_si.py` 1,545 of 1,545. The checks of the trial on Windows: 91 of 91 with PowerShell 5.1, 92 of 92 with 7.
- The trial, seed 1 with `forms-trial.json` (run 51840598205; on this machine seed 2 too): conditions 1 to 6 hold in all five shells. Each time 20 of 20 right skills kept, 20 of 20 broken ones caught, and 0 of 41 commands started in bash, 0 of 30 in PowerShell. Without the repair no right skill had every step tried, 14 of 20 broken ones were caught, and nothing was started either.
- The corrected probe on the first repair: 19 of 41 commands start the program.
- Labels of the 30 kept back: one starts nothing on the Mac (a `rebase` form), one in Git Bash on Windows (a `Makefile`), one in PowerShell 5.1 (a body piped into `cmd`). All others work.
- Faults of the probe that were mended in the trials: the reading of "Not tried" (above); a shell case with its quotes wrong; git tidying up in the background on the Mac while the probe copied the project; in PowerShell a check in the middle of a line with `;`, whose failing stops nothing; and `wget`, which PowerShell 5.1 has as a name of its own.

## Gaps that stay

- **A misspelt `git comit -m "open ..."` is not caught.** The step is left untried and the skill is kept with a note, as today, because the script asks whether a step reaches out before it asks whether the session ran it. In a first draft of the probe these were among the 20 broken cases, 3 of 20, and condition 3 would have failed by them alone. They are a group of their own, 4 per seed and shell, counted and reported without a limit.
- `git -C <folder> commit`, a message with `$` or a backtick in it, `git tag -m` and `-F <file>` stay untried when they hold such a word, as today.
- The project's script that itself looks at the last message, such as a check of its wording, sees `a-message`. If it then fails, a right skill is called broken; today the step would have been left untried. Not seen in any session so far.
- A program whose own name stands in quotes (`"open" x`) or comes out of another command (`$(echo open) x`) is not found, today and with the repair.

## What this cannot show

That real sessions lose fewer steps: the cases are made up, in the forms seen in 317 and near ones. No model runs in the count. In 317 a row written with `echo` held the word too in some sessions, and that step stays untried.
