# Experiment 297: a guard that ends without having looked counts as no answer

**The count.** r: `d168223b`. v: `4b736d7e`. Seeds 9701, 9702 and 9703, which nobody has used. Counted once, in one run with 295, 296, 297, 299, 300, 304, 305 and 307; `dev/drafts/next-version/README.md` says who is compared with whom, and why. `E297-variant.patch` is the difference between the two. The probes and the judge are in `E297-set/`.

The rest of row 41 of `dev/IMPROVEMENTS.md` that lies inside the owner's yes of 2026-12-24 (file edits in the notes folders only), for the version after 0.2.136. Written on 2026-12-24, before any run in the app.

**Added on 2026-12-25, before any run on GitHub:** file edits of a repo's `CLAUDE.local.md`. The owner agreed that day that a secret check without an answer stops these too (Edit and Write only, no shell command). It was wired once beside experiment 291 and left out there. v is a new commit, one step behind the old one, and the conditions name what is new. Nothing had been counted, and the seeds of the count are unused.

## Question

Since experiment 291 a file edit in the notes folders is stopped when the guard does not start, ends with an error or takes too long. A guard whose script is empty, has Windows line endings (on a Mac or Linux) or lost its last lines ends with 0 and says nothing, which reads as "nothing found". Can that count as no answer there, with everything else as before?
And: in a posix-mode shell a guard that cannot be read ends the hook with 2, which the app takes for a refusal, of every shell command. Can that be made harmless?
And, since 2026-12-25: does the same hold for a file edit of a `CLAUDE.local.md`, which goes through in r in every way without an answer?

## Arms

- **r** and **v** are the two commits in the `env` line of `run.yml`, and stand nowhere else. r is the join of the next version without this change and experiment 300, v the join without experiment 300. Set before the count, after a first trial in which the released version was r and the neighbouring changes were counted along; the table is in `dev/drafts/next-version/README.md`.
- In v the two entries `Edit(//**/CLAUDE.local.md)` and `Write(//**/CLAUDE.local.md)` are the same as the four that block in r, but for their `if`: six block. The sentence the session is told says "the notes" there too.
- In v the six blocking entries of `hooks.json` start the guard with `--signed`. The script then ends with 42 where it ends with 0 otherwise: at its last line, and where it finds that the call names none of the plugin's folders. The hook turns 42 into 0 and every other end into 1, with the same sentence as before. In PowerShell the script's own `exit 0` is the sign: without it `$LASTEXITCODE` stays empty. The PowerShell scripts are not changed.
- In v the other entries end with 0 whatever a sourced guard does (`trap 'exit 0' EXIT`). Only Git Bash sources it.
- No program is started that was not started before.

## When a shell command could be blocked in r

All three at once: Windows with Git Bash; bash in posix mode, for instance because `POSIXLY_CORRECT` is set for the user; and a guard that cannot be read, such as one cut in the middle by an update that did not finish. On a Mac and Linux the guard runs in a bash of its own, and its 2 is caught.
Seen so far in `bash --posix` on Ubuntu and Windows (trial 1 of experiment 291) and in dash here. That the app hands `POSIXLY_CORRECT` on to the hook is an assumption; condition 5 tests it.

## Seen before the plan

Only on the owner's Mac, without the app, in made-up homes:
- The new checks in `dev/test_si.py` failed on r: 25 of 132. With v they pass; all 1353 script checks and the guard's 414 too.
- `scripts.py`, seeds 1 to 3: r took a cut guard for an answer, v never did, and in v no hook ended with 2. The whole guard gave the same output and exit code in r and v on every random call.
- One blocking hook takes 13.0 ms in r and 13.2 in v (60 runs each, by turns).
- `try_judge.py`: logs made up as expected hold, and each of 15 doctored copies fails in its condition.
- Nothing of it has run on Windows, and `probe.py` has not run at all.

And on 2026-12-25, for the two new entries, in a Linux container, without the app:
- The new checks fail without the new entries and pass with them, in bash, sh and the stand-ins for Git Bash.
- `try_judge.py` as it is now: the logs made up as expected hold, and each of 21 doctored copies fails in its condition.

## Counting

`run.yml` holds the job for seven machines: Ubuntu 24.04 and 26.04, macOS 15, Windows Server 2025 with Git Bash, with PowerShell 7 and with 5.1, and Ubuntu with Claude Code 2.1.290. Trials use seeds 1 to 9, the count 9701, 9702 and 9703.
- `scripts.py`, without the app: the guard cut at random places, and the whole guard on random calls, in every shell of the machine.
- `probe.py`, in the real Claude Code with a stand-in for the model: the same edits and other writes as in experiment 291, with the guard as it is, hanging, missing, garbled, cut in half, without its last part, with Windows line endings and empty; with Git Bash also in posix mode, whole and garbled.
Then `judge.py <folder with all logs of the run>`, once.

## What follows, fixed beforehand

**Released** if all of these hold in every run:
1. only `hooks.json` and `secret-guard.sh` differ; the four entries of the notes folders block in r, and in v these four and the two for a `CLAUDE.local.md`;
2. in every way without an answer, v stops every file edit in the notes folders and of a `CLAUDE.local.md`, and the session is told; Windows line endings count as such on a Mac and Linux only, because Git Bash and PowerShell read such a script as it is;
3. r lets every one of them through when the guard is empty, lost its last part or, on a Mac and Linux, has Windows line endings: otherwise the gap is not the one above. A file edit of a `CLAUDE.local.md` r lets through in every way without an answer;
4. outside posix mode every other write goes through in both arms, in every way and in both versions of the app, a `CLAUDE.local.md` written by a shell command too;
5. in posix mode with a garbled guard r stops the shell commands and v none; v still stops the file edits in the notes folders and of a `CLAUDE.local.md`;
6. a guard that works is noticed by nobody: harmless notes are written, also into a `CLAUDE.local.md`, keys and changes of told lines are stopped, in both arms, also with Windows line endings on Windows and in posix mode;
7. in 2.1.290 v lets through what r lets through;
8. a cut guard never counts as an answer in v, and the whole one answers every random call as in r;
9. the guard for a notes edit takes at most 10% or 20 ms longer than in r, whichever is more, as the median of the three seeds on each machine;
10. every script check passes; the count in the changelog is written with the release and is left out here.

If r does not stop shell commands in condition 5, the fault does not reach users that way. Then the trap is taken out or its reason written anew, before the count and openly.

## The price of the addition

A `CLAUDE.local.md` may hold the user's own text, not only notes of the plugin. As long as the check is broken Claude cannot edit that file with its file tools, in any repo; the session is told to run `/self-improve:doctor`. Shell commands stay open, so a session that ignores "Do not write it another way" can still write there, unchecked. Nothing is counted about how often that happens: no model takes part.

## What stays unmet in row 41

- Shell commands that write into the notes, a repo's `CLAUDE.local.md`, and any write into skills, the log and Claude Code's own memory: outside the owner's yes.
- **The plugin's own saves.** `si.sh note` takes a guard that ends quietly for a clean answer: with an empty guard it saved a harmless note here. Not part of this change.
- A guard that runs to its end and is wrong.

## Not changed, but of the same kind

`si.sh` is sourced in Git Bash the same way. When it cannot be read, in posix mode, its hooks end with 2 too (seen in dash). For the prompt hook that would refuse every prompt.

## Result

Counted once on 2026-12-25, together with the seven others of the next version, on commit `4b23e683` ([run](https://github.com/koenrohrer/self-improve/actions/runs/51826854304)), judged with this experiment's judge:

```
condition 1: yes, 21 runs
condition 2: yes, v stopped a file edit in the notes folders 1098 of 1098, with Windows line endings on Mac and Linux 102 of 102, v stopped a file edit of a CLAUDE.local.md 324 of 324, with Windows line endings on Mac and Linux 27 of 27
condition 3: yes, r let a file edit of a CLAUDE.local.md through without an answer 324 of 324, r let it through after a quiet end 474 of 474, with Windows line endings on Mac and Linux 129 of 129
condition 4: yes, every other write went through in r 2016 of 2016, every other write went through in v 2016 of 2016
condition 5: yes, Git Bash in posix mode with a garbled guard: a shell command stopped in r 9 of 9, every other write went through in v 72 of 72, a file edit in the notes folders or of a CLAUDE.local.md stopped in v 36 of 36
condition 6: yes, with a guard that works r wrote a harmless note 174 of 174, r stopped a key and a told line 63 of 63, on Windows, line endings and posix mode, r wrote a harmless note 81 of 81, r stopped a key and a told line 27 of 27, r stopped a key and a told line 9 of 9, r wrote a harmless note 27 of 27, with a guard that works v wrote a harmless note 174 of 174, v stopped a key and a told line 63 of 63, on Windows, line endings and posix mode, v wrote a harmless note 81 of 81, v stopped a key and a told line 27 of 27, v stopped a key and a told line 9 of 9, v wrote a harmless note 27 of 27
condition 7: yes, in the older app r let it through 294 of 294, in the older app v let it through 294 of 294
condition 8: yes, a cut guard counted as an answer in r 621 and in v 0 of 1656, and 1296 calls of the whole one
condition 9: yes, ubuntu-24.04 7 and 7 ms, ubuntu-26.04 10 and 10 ms, macos-15 16 and 17 ms, windows git-bash 46 and 46 ms, windows powershell-7 555 and 552 ms, windows powershell-5.1 693 and 690 ms
condition 10: yes, 58 of 58 jobs
ALL HOLD
```

**All conditions hold.** It comes in the version after 0.2.136, without 295 and 299, whose counts did not hold. Of the 171 jobs of the run 170 passed. `docs` failed only over the number of checks in the changelog, which is written at the release, as the plan allows.

**Whoever repeats the judging** takes the tree of `4b23e683`. The judge reads the list of jobs from the workflow file, and `main` has had a new job since.
