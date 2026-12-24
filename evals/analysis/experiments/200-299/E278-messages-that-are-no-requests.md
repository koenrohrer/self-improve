# Experiment 278: messages that Claude Code or another session sends are no requests

Written on 2026-12-24, before its counted run. Experiments 274 to 280 are counted in one run, on one commit that holds all their changes (`e5c3b271`, with the jobs of the count on top); `dev/drafts/joint-274/` puts it together. So the condition on the jobs of the checks is judged on all of them together. If one experiment does not hold, its change is taken out and all release checks run again on what is left.

## The fault

Claude Code also sends messages itself: a task in the background is done, another session writes or has finished. They reach the plugin's prompt hook like a message the user typed. So they got the reminder to save, landed on the list of workflows done once, and in ask mode counted as a new message of the user's, which opens a proposal that the user has not answered.

## The change (`lib/prompt.sh`, `win/si.ps1`)

The hook ends at once, says nothing and notes nothing, when the message begins with `<task-notification>`, `[SYSTEM NOTIFICATION - NOT USER INPUT]` or `<cross-session-message`, or when it ends with `</side-sessions-event>`. A message that only names such a tag is a request as before.

## Arms

r: `17fce3e7`, 0.2.134 with the changes of 274 to 276. v: `0a6f7da8`, r with this one. **There is no probe.** The answer to a fixed message is the same each time, so there is nothing to draw by chance and there are no seeds. What decides are the script checks, with a control that shows that the new ones see the fault:

- **With the new version:** the jobs of the checks, on the commit of the run. The later changes in it (277, 279 and 280) do not touch the two scripts.
- **The control, once per system** (`e278-control`): the same commit, with `lib/prompt.sh` and `win/si.ps1` of `17fce3e7` put in their place. All of `dev/test_si.py` runs with bash on Ubuntu 26.04 and macOS 15, and all of `dev/test_windows.py alone` on Windows Server 2025 without any bash, with PowerShell 5.1 and 7.

**The change brought three checks, and two of them can see the fault:**

| Check | Where | In the control |
|---|---|---|
| "prompt: a message Claude Code or another session sent is no request and no answer" | `dev/test_si.py` | has to fail |
| "a message Claude Code or another session sent is no request and no answer" | `dev/test_windows.py`, once per PowerShell | has to fail, in both |
| "prompt: and one that only names such a tag still is" | `dev/test_si.py` | has to pass: it guards against going too far, and the old script did not go there at all |

## Conditions, fixed before the run

1. **With the new version** every check of `test_si` passes on Ubuntu 26.04 and macOS 15, and every check of `test_windows.py alone` on Windows.
2. **The control in bash:** on both systems exactly the first check of the table fails and no other, out of as many checks as with the new version.
3. **The control in PowerShell:** exactly the second check fails, for 5.1 and for 7, and no other, out of as many checks as with the new version.
4. **All jobs of the checks** are green on the same commit; only `docs` may fail, over the release texts.

One that does not hold: the change does not go out. In the control, too, only the two scripts named may be the old ones; the job prints which were replaced, and the judge reads it. Job and judge lie here in `E278-set/`, what changes in `E278-variant.patch`.

## A job that fails on its own time limit, fixed beforehand

A job that fails only on its own time limit, in code the change does not touch, is started again once, and both results are reported. It is the same commit, and the second result counts. If the job fails again, or fails over anything else as well, the condition does not hold. This is about the jobs of the checks. The jobs of this experiment run the changed code, so their limits, and any condition on time in this plan, get no second go.

## Known before the plan

Tried on a Mac on 2026-12-24, with the scripts in `dev/drafts/joint-274/`: with the new version 1,282 of 1,282 checks of `test_si` passed, with the old scripts 1,281, and the one that failed was the first of the table. On GitHub the control ran on 2026-12-24 on all three systems, on an earlier state of 279 ([run](https://github.com/koenrohrer/self-improve/actions/runs/51648989034)): on Ubuntu and macOS the first check of the table failed and no other, on Windows the second, for 5.1 and for 7, and no other.

## Not covered

- **The real app:** no session with Claude Code was run for this. The messages in the checks are made up in the forms named above; a form that is not among them still counts as a request.
- **A message of the user's own that begins with one of these tags**, or ends with the last one, for instance a pasted one, counts as no request now.
- **Git Bash on Windows:** the checks with the new version run there, the control does not.
- Whether such messages had led to a wrong save was not measured.

## Result

Counted once together with the others of 274 to 280, on commit `9213674f` ([run](https://github.com/koenrohrer/self-improve/actions/runs/51659878135)), judged with this experiment's judge:

```
condition 1: yes, with the new version 1292 of 1292 in scripts (ubuntu-26.04, test_si), 1284 of 1284 in scripts (macos-15, test_si), 851 of 851 in windows-without-git-bash (alone)
condition 2: yes, with the old scripts failed: 1 on ubuntu-26.04, 1 on macos-15
condition 3: yes, with the old scripts failed: 2 on windows-2025
condition 4, the jobs of the checks: judged for the whole run, see the plan
ALL HOLD
```

**All conditions hold.** Released in 0.2.135.
