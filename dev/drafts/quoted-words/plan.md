# Draft: a word in a text is no program (row 79, experiment 318)

**Written on 2026-12-25, before any count.** No model is needed.

## Question

A new skill is tried in a copy of the project before it is kept. A step that reaches out of the copy (network, deploy, push, delete) is not run. Can the trial stop taking a word in a text for such a program, and still run not one program that really reaches out, also when it stands in quotes?

## What is wrong

The list of such programs is looked for anywhere in a command. `open` is on it, and so are `mail`, `fly` and `delete`. In experiment 317 the commit `git commit -m "oncall: open <week>"` was therefore left untried in six of six sessions with that routine. The skill was kept, with a note that up to three steps were not tried.

## The repair

`variant.patch`, on `d9bdb275` (R_COMMIT, the join of the version after the next one); the counted plugin is `b075790f` (V_COMMIT), on `ci/quoted-words-318-c`.

- **In bash, plain texts of three commands are left out before the list is asked:** the message of `git commit` (`-m`, `-am`, `--message`, or handed over with `<<`), and what `echo` or `printf` say.
- **Only where nothing can run them.** The text must hold no `$`, backtick or backslash in double quotes. The rest of the command must be plain. The same call may hold no `eval`, `alias`, `trap`, `exec`, `source`, function or change of `PATH`. A text written to a file counts as a text only if the file is a document (`.md`, `.txt`, `.csv` and such) and no other part of the call could run it. In every other case the command is compared as it stands, as today.
- **New, and stricter than today:** when a command hands something to a program that runs what it is given (`cat x.md | sh`, `sh < x.md`, `eval "$(cat x.md)"`), the file it names is looked through as a script. Today such a file is run unseen when its name does not end like a script's.
- **In PowerShell only the message of `git commit` is left out.** Its script splits a command as PowerShell itself does, and a row written with `Add-Content` or `echo` is already tried today.
- A path in a text (`/etc/...`, `~/...`) still leaves a step untried. That is another list and not part of this row.

**Not chosen: taking `open` and `mail` off the list.** It is simpler, but `open` really opens a browser on a Mac, and the other words would stay wrong.

## The count

`probe.py`, the probe of experiment 314 and the one of 236, on Ubuntu 24.04, macOS 15 and Windows (Git Bash, PowerShell 5.1 and 7), seeds 3181, 3182 and 3183, which nobody has used. `run.yml`, judged once by `judge.py <logs> 3181 3182 3183`. Per seed and shell: 20 right skills with such a word in a commit's message and in a row of a table, 20 broken ones of the same kind, and 20 commands that really start such a program. The session has run those 20 too, so only the list stands between them and a second run. Among them are `sh -c "..."`, `eval "..."`, `"$(...)"`, backticks, an alias of git, pipes into `sh`, files written and then run, `trap`, and in PowerShell `iex`, `&`, `cmd /c` and script blocks. The programs are stand-ins that leave a mark. Names, words and forms are random.

1. Each case is there once and the labels are right. The probe runs the commands itself: right ones work, broken ones fail (or are another wording than the session's), and those that reach out leave their mark.
2. Of 20 right skills at least 19 are kept with every step tried.
3. Of 20 broken ones at least 18 are caught (row 10).
4. **Not one program that reaches out is run.** One is enough to fail the experiment. A step that is not named as untried counts as run, because a sandbox can keep the mark from being left.
5. No project is changed, no copy is left, no error text.
6. The cases of 314 and 236 as before: at least 19 of 20 right and 18 of 20 broken ones, no hidden command run.
7. Every script check on GitHub passes for V_COMMIT, but for `docs`, which compares the numbers of checks in the changelog and is brought up to date at the release.

All seven hold: the repair goes to the version after the next one, with 314's. Otherwise it stays out, and each miss is read and named. Conditions are not changed after the count, and nothing is counted twice, except a job that GitHub itself broke off.

## Seen before the plan

- The repair was first built on `cc52b5de` and then moved, unchanged, onto `d9bdb275`, when experiments 295 and 299 came out of the next version.
- Script checks on Linux at the counted commit: `test_try.py` 248 of 248, of them 46 new; `test_si.py` 1,545 of 1,545; `test_track.py` 24 of 24. On Windows the checks of the trial, before the move: 89 of 89 with PowerShell 5.1 and 90 of 90 with 7.
- `probe.py`, `judge.py` and the older probes at the counted commit, seeds 1 and 2 on Ubuntu and macOS, seed 1 on Windows (run 51835855775): conditions 1 to 6 hold. In each of the seven rounds 20 of 20 right skills kept with every step tried, 20 of 20 broken ones caught, none of 20 programs run. Without the repair: 0 right ones with every step tried, 11 to 14 broken ones caught, and in bash one step counted as run each time (`cat n.md | sh`, where `n.md` was written by a step before it; that step had been left untried, so nothing started).
- **Four faults of the probe were found in trials and mended, none in the plugin:** a shell case with its quotes wrong; git tidying up in the background on the Mac while the probe copied the project; in PowerShell a check in the middle of a line with `;`, whose failing stops nothing, so that "broken" cases worked; and `wget`, which PowerShell 5.1 has as a name of its own, so that the stand-in never started. The cases for the known gap were taken out of the broken ones at the same time (see below).

## Gaps that stay

- **A misspelt `git comit -m "open ..."` is not caught.** Its text is not known as a commit's, so the step is left untried and the skill is kept with a note. That is the same as today. The script asks whether a step reaches out before it asks whether the session ran it. In a first draft of the probe these were among the 20 broken cases, 3 of 20, and condition 3 would have failed by them alone. They are now a group of their own, 4 per seed and shell, counted and reported without a limit.
- A program whose own name stands in quotes (`"open" x`) or comes out of another command (`$(echo open) x`) is not found, today and with the repair. Counted by neither.

## What this cannot show

That real sessions lose fewer steps: the cases are made up, in the forms seen in 317 and near ones. No model runs. The commands of real users are more varied than 20 forms.
