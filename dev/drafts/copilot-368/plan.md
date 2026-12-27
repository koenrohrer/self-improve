# Experiment 368: faults with VS Code's Copilot on Windows

Rows 126 to 128. The look came first and nothing in it was judged: `look.mjs` reads VS Code's files, `probe.py` sends 33 made-up inputs to the hooks in PowerShell 5.1 and 7 (run 52015728321), and `app.cjs` runs VS Code 1.151.1
itself with a stand-in for the model. Two faults that are small enough to repair came out of it:

1. **Row 126.** While another program holds a notes file open, a new chat gets no rules and no notes, and says that the computer does not let the plugin's scripts run.
2. **Row 127.** VS Code takes a patch whose `*** Add File:` line has a blank in front. The guard does not see the file's name then, and a key goes into the notes. Seen in the app with three GPT models.

## The count

`python dev/test_copilot_windows.py hooks` for PowerShell 5.1 and 7 on GitHub's Windows Server 2025, without Git Bash and Claude Code: **new**, the branch, and **old**, the same with `copilot.ps1` of f7298718.

## What follows, fixed beforehand

- It passes when in both shells every check passes with **new**, and with **old** exactly two fail: "a notes file that another program holds" and "a patch with a blank before the file's line".
- If not, the repair that failed is not handed over. A job that GitHub ends for a reason of its own is run again.
- Not tested by it: a real Copilot chat, a company's laptop, Windows 10 and 11.

## Result, 2026-12-26: passed

Run 52016665017, commit c2a6a855, each job once. With the repairs 486 of 486 checks pass in PowerShell 5.1 and in 7. With the old `copilot.ps1` 484 of 486 pass in each, and the two that fail are the two named above. What was found and not repaired is row 128.

Run 52017662994, commit 66732264: the repaired plugin in VS Code 1.151.1 itself, with and without PowerShell 7, 0 of 14 checks failed in each. `dev/test_docs.py`: only the number of checks in the changelog is off, by the four new ones; whoever joins this writes it. The workflow of the runs is in c2a6a855 and 66732264.

# Second part: the two gaps where a key gets past the guard (row 128, a and b)

Asked for by the coordinator. `short.ps1` looked first: on GitHub's Windows both PowerShells write a short name out with `GetFullPath`, also for a file that is not there yet. The guard already does that, but leaves before it when the input has no `.claude` in it.

- **a, `CLAUDE~1`:** the guard no longer leaves at that name. For the file tools and patches only: a shell command that uses it stays open, because the way out would refuse commands that pass today.
- **b, a file moved into the notes by a patch:** its lines are looked at too, but for those that the patch takes out; not when it was in the notes already, and not above 200 KB.

**The count:** `python dev/test_copilot_windows.py hooks` in PowerShell 5.1 and 7, **new** (the branch) and **old** (`secret-guard.ps1` and `copilot.ps1` of c29e8a06), and `app.cjs` with gpt-5.5 as the stand-in's name, new and old.

**It passes when** with new every check passes in both shells; with old exactly the five fail that want a refusal (three with a short name, two moves), and none that wants "let through"; and in the app a key gets into the notes by each of the two ways with old, by neither with new, while the two plain patches are taken in both. If a gap does not open in the app, its repair is not handed over.

## Result of the second part, 2026-12-26: passed

New: run 52018208193, commit 6959cb0c. 500 of 500 checks pass in PowerShell 5.1 and in 7; in VS Code 1.151.1 both patches with a key were refused and both plain ones taken. Old: run 52018941014. 495 of 500 pass in each PowerShell, and exactly the five named fail; in VS Code both keys got into the notes. The three old jobs of the first run ended before they tested anything, because the plan's id of the old commit had a wrong last digit; they were run once more with the right one, on the same tests.
Not tested: a real model, and names Windows makes when four others in the folder begin alike (they no longer read `CLAUDE~`).

# Third part: a line that the patch removes somewhere else (row 128, b)

Found by the joining thread by reading: the look into a moved file passes over every line that the patch removes anywhere. Repaired: only lines removed from that file count, each as often as it is removed.
**The count:** the hooks part in PowerShell 5.1 and 7, **new** (the branch, on the join 58edee3d) and **old** (`copilot.ps1` of 58edee3d). **It passes when** every check passes with new, and with old exactly two fail: "moved in, and the key goes out of another file only" and "moved in, and one of two equal keys goes out". If those two do not fail with old, the gap is not real and nothing is handed over.

**Result, 2026-12-26: passed.** Run 52020210560, commit 1335b837. New: 510 of 510 in PowerShell 5.1 and in 7. Old: 508 of 510 in each, and the two that fail are the two named. By script only; these two patches were not sent through VS Code itself.

# Fourth part: a moved file that another program is writing to (row 128, b)

Found by the review of 0.2.140 (`dev/drafts/review-140/copilot.py` on koen/project-thread-byxjm8): the guard cannot read such a file and lets the patch through. Repaired: it is opened in a way that allows the other program its writing.
**The count:** the hooks part in PowerShell 5.1 and 7 and `app.cjs` with gpt-5.5 as the stand-in's name, **new** (the branch, on the join 53115c00) and **old** (`copilot.ps1` of 53115c00). **It passes when** every check passes with new; with old exactly one fails in each shell, "a file with a key moved into the notes while another program writes to it"; and in the app that key gets into the notes with old and not with new, while the plain file is moved in both. If the app does not move such a file, the repair is not needed and is not handed over.

**Result, 2026-12-27: passed.** Run 52069817146, commit 2b69f3ec, each job once. New: 512 of 512 in PowerShell 5.1 and in 7, and in VS Code 1.151.1 the patch with the key was refused and the plain one taken. Old: 511 of 512 in each, the one that fails is the one named, and in VS Code the key got into the notes. Not tested: a file that another program keeps to itself alone, which the guard still cannot read.
