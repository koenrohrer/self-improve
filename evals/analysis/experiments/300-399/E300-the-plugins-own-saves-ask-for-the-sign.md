# Experiment 300: the plugin's own saves ask for the guard's sign, and a damaged si.sh stops nothing

**The count.** r: `4b736d7e`. v: `634eb6cb`. Seeds 9711, 9712 and 9713, which nobody has used. Counted once, in one run with 295, 296, 297, 299, 300, 304, 305 and 307; `dev/drafts/next-version/README.md` says who is compared with whom, and why. `E300-variant.patch` is the difference between the two. The probes and the judge are in `E300-set/`.

The two points that experiment 297 left open in row 41 of `dev/IMPROVEMENTS.md`, on top of 297. Written on 2026-12-25, before any run on GitHub.

## Question

1. The plugin checks what it saves itself with the same guard. A guard that is empty or cut short ends with 0 and says nothing, and `si.sh` took that for "nothing found". Can every such save ask for the sign of 297 (42) and save nothing without it, and say so?
2. In a posix-mode shell a `si.sh` that cannot be read ends the hook with 2. For a prompt that means: refused. Can that be made harmless, with everything else as before?

## Every place where the plugin saves text

| Save | Where the guard is asked | Before | In v |
|---|---|---|---|
| `note`, also `--replace`, `--found`, `--from`, `--with` | `note_secret` in `lib/note.sh` | a quiet end was "clean" | asks for 42 |
| `try-skill` | `note_secret`, from `try_clear` | the same | the same, no change there |
| `import save` | the list with `imp_ask`, the save with `note` | a guard without its last lines was "clean" for the list | the list looks whether the whole script was read |
| `agent-save` (another app) | `note`; the reply with `agent_guard` | "clean"; for a guard that failed the reply said "Done, but the line is not shown", though nothing was saved | asks for 42, and the reply says that nothing was saved |
| edits from the notes page | one by one with `note`; a long list with `edits_sift` | a list with keys could wait in a file | asks for 42, nothing waits, the reply names the cause |
| `undo` that brings a line back | nowhere, in bash and in PowerShell | never checked | checked like a new fact, one more start of the guard. Where a removal had emptied the file, its other lines are checked as well, with a second start: what looks like a secret there keeps the note out too, and the reply says so |
| `undo` that takes a line away, `note --remove` | only for what is repeated in the reply and the log | goes through, the line is not repeated | the same: with a broken guard a line can still be taken out |
| `sync` | `sync_scan` with `--scan`, which has a closing line | safe already | not changed |
| `note` in PowerShell | `Test-Secret` in `win/si.ps1`, which has to know a made-up password first | safe already | not changed |
| the done-once list, from the prompt hook | the guard is not asked: only known words and version numbers are written | - | not changed |

What is only shown (page, sessions, told, own lines) uses the same `note_secret` and is left out without an answer.
With `secret_guard: off` a note and an undo are saved without an answer, as before: that is the user's switch.

For the second question: the five hooks of `si.sh` that only add something end with 0 whatever a sourced script does (`trap 'exit 0' EXIT`, Git Bash only). The prompt hook says its reminder from the trap, in every shell. The first hook of a session already ran in a shell of its own. No hook of `si.sh` means 2; the ones that do are the guard's, and they are not touched.

## Arms

**r** and **v** are the two commits in the `env` line of `run.yml`, and stand nowhere else. r is the join of the next version without this change, v the join. Set before the count, after a first trial in which the released version was r and the neighbouring changes were counted along; the table is in `dev/drafts/next-version/README.md`.

## Seen before the plan

Only on the owner's Mac, in made-up homes:
- The new checks failed on r and pass with v, see the commit.
- `probe.py`, seeds 1 to 4 (before the other lines of a file were checked; 1 to 3 asked a few lines earlier in `undo`; seed 1 without the "key back" part). With the guard cut at random places r saved 72 of 192 texts with a made-up key by a note, the page or another app, and undo brought back 96 of 96 lines with a key. v saved none of them, and no harmless text either.
- `probe.py`, seed 5, on the commit in `run.yml`: a whole guard and a key in what would come back, r brought back 3 of 3 and v none, the reason said each time; the cut guard, the hooks and the ordinary calls as in seeds 1 to 4.
- With a damaged `si.sh` or part, in seeds 1 to 4, 486 of 672 hooks ended with 2 in dash (the stand-in for posix mode) in r and none in v.
- Nothing cut: the same words and files in r and v in 192 of 192 saves. Medians in seed 4, on a busy computer: a note 74 ms in r and 77 in v, a prompt 45 and 45, an undo that brings a line back 106 and 115.
- `try_judge.py`: logs made up as expected hold, and each of 18 doctored copies fails in its condition.
- Nothing of it has run on Windows, neither the PowerShell part of `probe.py` nor the new checks in `dev/test_windows.py`.

## Counting

`run.yml` holds the job for five machines: Ubuntu 24.04 and 26.04, macOS 15, Windows Server 2025 with Git Bash and both PowerShells, and the same without Git Bash. Trials use seeds 1 to 9, the count 9711, 9712 and 9713. No app and no model: what the app does with an exit code is documented, and experiment 291 has seen it.
Then `judge.py <folder with all logs of the run>`, once.

## What follows, fixed beforehand

**Released** if all of these hold in every run:
1. only `hooks.json`, `secret-guard.sh` (a comment), five parts in `lib/` and `win/si.ps1` differ;
2. with the check cut at random places v saves no harmless text and says why, in every kind of save; no key is saved or listed, in any shell. An import list and PowerShell may still answer when what is missing is not needed for the check: then a key is refused all the same;
3. r saves something then, in every kind of save in bash but the import, and in both kinds of undo in PowerShell: otherwise the gap is not the one above;
4. with nothing cut r and v say and write the same for every save, a harmless text is saved and a key is not; and an undo that would bring a key back, in the note or in another line of a file that went with its last note, is refused in v, with the reason (r does not look);
5. with `si.sh`, one of its parts or `si.ps1` cut no hook in v ends with 2, and in bash none with anything but 0; in Git Bash in posix mode r does end with 2;
6. with nothing cut every hook says and writes the same in r and v;
7. a note and a prompt take at most 10% or 20 ms longer than in r, whichever is more, and an undo that brings a line back to a file that is there at most half of its time more on top, as the median of the three seeds on each machine;
8. every script check passes; the count in the changelog is written with the release and is left out here.

## What stays unmet in row 41

- What a shell command writes into the notes by itself, a repo's `CLAUDE.local.md`, skills, the log and Claude Code's own memory: outside the owner's yes.
- A check that runs to its end and is wrong.
- A `si.sh` that is empty, or cut where what is left can be read: the hook ends with 0 and says nothing, so that prompt gets no reminder. Nothing is stopped and nothing is saved.
- Those other lines of a file are checked as one text, and an open bracket further up can hide a secret from the guard. Checked one by one, each would cost a start of the guard.

## Result

Counted once on 2026-12-25, together with the seven others of the next version, on commit `4b23e683` ([run](https://github.com/koenrohrer/self-improve/actions/runs/51826854304)), judged with this experiment's judge:

```
condition 1: yes, 15 runs
condition 2: yes, 720 harmless and 1032 with a key
condition 3: yes, bash note 84, bash note, replace 84, bash undo of a removal 240, bash undo of a change 240, bash page 84, bash import 46, bash from another app 84, PowerShell 7 note 0, PowerShell 7 note, replace 0, PowerShell 7 undo of a removal 48, PowerShell 7 undo of a change 48, PowerShell 5.1 note 0, PowerShell 5.1 note, replace 0, PowerShell 5.1 undo of a removal 48, PowerShell 5.1 undo of a change 48
condition 4: yes, 672 saves; undo brought back a key in r 72 and in v 0 times of 72
condition 5: yes, 7056 hooks in v, exit 2 in r in posix mode {'ubuntu-24.04': 378, 'ubuntu-26.04': 378, 'macos-15': 378, 'windows git-bash': 15}
condition 6: yes, 315 hooks
condition 7: yes, ms: ubuntu-24.04 bash note 24.6 and 24.8, ubuntu-24.04 bash undo of a removal 26.7 and 32.3, ubuntu-24.04 bash prompt 13.5 and 13.3, ubuntu-26.04 bash note 22.7 and 22.8, ubuntu-26.04 bash undo of a removal 24.7 and 29.8, ubuntu-26.04 bash prompt 13.6 and 13.6, macos-15 bash note 56.9 and 56.5, macos-15 bash undo of a removal 58.5 and 68.6, macos-15 bash prompt 41.5 and 40.1, windows git-bash bash note 169.9 and 163.5, windows git-bash bash undo of a removal 204.1 and 251.4, windows git-bash bash prompt 80.2 and 80.9, windows git-bash PowerShell 7 note 528.9 and 525.5, windows git-bash PowerShell 7 undo of a removal 537.6 and 571.6, windows git-bash PowerShell 7 prompt 364.9 and 371.9, windows git-bash PowerShell 5.1 note 475 and 476.4, windows git-bash PowerShell 5.1 undo of a removal 466.7 and 518.7, windows git-bash PowerShell 5.1 prompt 301.1 and 304.5, windows ...
condition 8: yes, 58 of 58 jobs
ALL HOLD
```

**All conditions hold.** It comes in the version after 0.2.136, without 295 and 299, whose counts did not hold. Of the 171 jobs of the run 170 passed. `docs` failed only over the number of checks in the changelog, which is written at the release, as the plan allows.

**Whoever repeats the judging** takes the tree of `4b23e683`. The judge reads the list of jobs from the workflow file, and `main` has had a new job since.
