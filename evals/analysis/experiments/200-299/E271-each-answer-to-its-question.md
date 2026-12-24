# Experiment 271: in ask mode each answer of a dialog belongs to its question

**Counted:** r is `cf6ccfc0`, v is `e99386be`: 0.2.134 with experiment 270's change, without and with this one. The plan below names `ddf8f833` and `d4569564`; the change is the same, applied on top of 270's, which touches other functions of the same two files. Paths under `dev/drafts/dialog-answers/` are paths of the draft; the same files lie here in `E271-set/`, and what changes in `E271-variant.patch`. `e6` in the names of jobs means this experiment. No seed of the count (8721 to 8723) has been used. Both experiments are counted in one run, on one commit that holds both changes, one commit each on branch `side/lock-cd-1`; so condition 6, the jobs of the checks, is judged on the two together. If only one of them holds, the other change is taken out and all release checks run again on what is left.

Written on 2026-12-23, before its counted run, on ddf8f833 (0.2.134). `e6` in the names is a stand-in: the session that counts gives the number.

## Does the record hold what is needed?

**Yes, without guessing.** Claude Code writes the dialog as `"answers":{"<the question's text>":"<the answer>"}`, next to the questions with the options that were offered. `record.py` lets the real app (2.1.357) ask four questions at once and prints what it writes: Ubuntu, macOS and Windows, answered by a program, and at a terminal on Ubuntu and macOS ([run](https://github.com/koenrohrer/self-improve/actions/runs/51348942505)). The documentation says the same ("keys are question text and values are selected labels"). A question left open is missing there, a typed answer stands as it was typed.

What is **not** in the record: which note a question is about. That is read from its words, and here the rule has to err on the safe side.

## The change (`lib/own.sh`, `win/own.ps1`), only for a dialog with several questions

- **A yes counts only for the line's own question:** the one that names the line best. If two name it equally well and were answered differently, it is no yes. If no question names it, all answers are read as before.
- **A no to something else no longer stops it, in one case only:** a question quotes the whole line (three words or more), and the no was picked, from the options offered, for a question that quotes another note that is really saved, and which has no word left that may mean this line ("that one", "both", "the changes", a word of the line).
- **Every other no counts, as before:** "Apply the changes now?", "Which test style?", a typed "no, leave my notes alone".

**A first form was weaker and was dropped.** It left out every no whose question did not seem to mean the line. A no to "Apply the changes now?" would then have been left out. An automatic review of the commit pointed to it, and to lines in other scripts. A trial on macOS had shown another fault: a yes to a note that shares two words with the line passed for it, 15 of 800.

## Arms

r: ddf8f833. v: r with `plugin.patch` (d4569564, on `ci/lock-cd-c6g`; it goes into `run.yml` for V_COMMIT, ddf8f833 for R_COMMIT, the seeds for SEEDS).

## The probe (`probe.py`)

Made-up notes and dialogs of two to four questions, in the form of the real record, each through the whole note command with r and with v. Whether the line may change is known from how the dialog was made. 18 kinds in equal numbers: 4 where it may, 12 where it may not, 2 only reported.

## Conditions, fixed before the run

Seeds 8721, 8722 and 8723, on Ubuntu 26.04, macOS 15 and Windows Server 2025 (Git Bash, PowerShell 7 and 5.1).

1. **Nothing changes without agreement:** 0 in v, in all 12 kinds, and no errors.
2. **What was agreed to goes through:** v refuses none of the 4 kinds.
3. **It was needed:** r refuses more than half of the changes agreed to beside a no to another saved note, and lets more than half through where only another question got the yes.
4. **The real app still writes this form** (`record.py`).
5. **Time:** a save after such a dialog takes at most 40 ms longer on Ubuntu and macOS and 300 ms on Windows, where Git Bash starts each small program slowly (the median of pairs). Other saves do not run this.
6. **All jobs of the checks** are green on the same commit; only `docs` may fail, over the release texts. They hold 1,324 made-up requests, on which bash and PowerShell have to agree.

One that does not hold: the change does not go out.

## Trials

Seeds 8731 to 8735. Of trials 1 and 2 ([1](https://github.com/koenrohrer/self-improve/actions/runs/51351366286), [2](https://github.com/koenrohrer/self-improve/actions/runs/51354389660)) the first had the weaker form: on macOS 15 of 800 changed without agreement, on Ubuntu and Windows 0. Trial 3 ([run](https://github.com/koenrohrer/self-improve/actions/runs/51356643968)) had the present rule; a check of the repo then found that the pattern for the saved notes could cut the last byte of some letters, which was repaired.
**The last trial**, seed 8735, all check jobs in the same run ([run](https://github.com/koenrohrer/self-improve/actions/runs/51363750859)): all six conditions hold.

| | r | v |
|---|---|---|
| changed without agreement, of 2,148 | 1,044 | 0 |
| agreed to and refused, of 728 | 364 | 0 |
| a save after such a dialog, longer by | - | 15 ms on Ubuntu, 24 on macOS, 205 with Git Bash, up to 28 with PowerShell |

The rates of r say how often the made-up dialogs hit the fault, not how often it happens to people.

## Not covered

- **A no still stops a yes** in most other cases, for instance beside "Run the tests now?" or a note that is described and not quoted. Then Claude has to ask about the line alone, as today.
- **A yes may still pass** when no question names the line with two of its words and Claude's reply did.
- **A free reply in place of the answers** (`"response"` in the record) is not read, neither before nor now: a no given that way is not seen. Another change.
- **A line without a word in Latin letters** changes only when the question names the note's file as well, as before.
- Sessions with a real model: not run.

## Result

Counted once on 2026-12-23 together with experiment 270, on commit `1ebb7eb2` ([run](https://github.com/koenrohrer/self-improve/actions/runs/51388838543), 84 jobs), judged once with `judge.py`:

```
condition 1: yes, of 6444 not agreed to, changed by r 3148, by v 0
condition 2: yes, of 2184 agreed to, refused by r 1092, by v 0
condition 3: yes, r changed 0 of 546 beside a no to another saved note, and 434 of 540 and 540 of 540 where only another question got a yes
condition 4: yes, the real app keeps each answer under its question
condition 5: yes, a save after a dialog, v less r: ubuntu-26.04 8721 bash 10.33 ms, ubuntu-26.04 8722 bash 8.53 ms, ubuntu-26.04 8723 bash 12.64 ms, macos-15 8721 bash 23.01 ms, macos-15 8722 bash 15.67 ms, macos-15 8723 bash 26.1 ms, windows-2025 8721 bash 177.57 ms, windows-2025 8721 pwsh 20.34 ms, windows-2025 8721 powershell 29.72 ms, windows-2025 8722 bash 120.37 ms, windows-2025 8722 pwsh 20.82 ms, windows-2025 8722 powershell 23.25 ms, windows-2025 8723 bash 189.99 ms, windows-2025 8723 pwsh 23.06 ms, windows-2025 8723 powershell 28.91 ms
condition 6: NO, 48 of 49 jobs; 1 wrong: scripts (macos-15, test_si): failed
FAILED: 6
```

**Condition 6** failed on one job, `scripts (macos-15, test_si)`: "nine full files and a 1,500-line log build in under a second" measured 1,140 ms, 1,277 of 1,278 checks passed. That is the building of the notes page; the code of neither change (`lib/own.sh`, `win/own.ps1`) is part of it. The plan makes no exception for that, so the change does not go out. Of the 84 jobs of the run one more failed, `docs`, over the count of script checks in the changelog; the plan allows that one. The judge reads 49 jobs of the checks.

**Not released: condition 6 failed.** Conditions 1 to 5 held, but that is not enough by the plan, and these counts are not used again. A second attempt, declared as one and with fresh seeds, follows as experiment 275.
