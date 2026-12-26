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
