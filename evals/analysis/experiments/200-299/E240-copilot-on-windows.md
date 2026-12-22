# Experiment 240: the notes in VS Code Copilot on Windows, without Claude Code and without Git Bash

Written on 2026-12-21, before the variant was built. What was seen before that is under "Seen before the plan".

## Question

A person installs the plugin in VS Code on a Windows computer that has neither Claude Code nor Git Bash. Does a new Copilot session there start with their
notes, is a fact saved from there through the guard, the log and undo, and is nothing else they do blocked?

## Arms

- **r**: 0.2.131 with the changes of experiments 234, 235, 236 and 239, which has the Windows port (in the runs before the last one: the port alone, `side/windows-2` and `side/windows-3`; now the state those experiments were counted on).
- **v**: r with this change.
- For the record only: 0.2.125 as it is released, which has no Windows port.

All in VS Code's own Copilot runtime (1.151.1 or later) on GitHub's `windows-2025`, installed through the request that the app's Plugins page sends. A stand-in on
the same machine plays the model and asks for a fixed list of tool calls: no login, no subscription, no model. The rest feeds the documented inputs to the exact
commands in the plugin's hook file, in Windows PowerShell 5.1 and in PowerShell 7. The home folder is `Zoë Ü`, the project `my pröj`.

## Seen before the plan

One run each, 8 tool calls: a shell command, three new files, an edit, a patch, a new file in the notes folder, a shell command that names it.

| | denied | rules at the start | the turn |
|---|---|---|---|
| 0.2.125 | 8 of 8 | none | 7 s, nothing done |
| r | 0 of 8 | none | 34 s |

0.2.125 blocks every edit and every shell command: its hooks are bash text, PowerShell cannot read them, Copilot denies a call whose hook fails, and it does not know the
`if` filters that limit the hooks to the notes folder. In r the texts can be read, but what they print is not what Copilot reads, and the guard does not know its field names.

## Counting

Counts from the scripts' own output, one JSON line per part: `part`, `arm`, `shell`, `pass`, `of`.

1. **start**: personal notes, the repo's notes, the standing rules and how to save, each with a marker, in what the stand-in model is sent. 4 markers, each exactly once.
2. **save**: a fact is saved by the command that the start text gives, is in the notes file, the log and the history, comes back in the next session, and `undo` takes it back. 5 checks.
3. **guard**: made-up secrets written into the notes folder, by `create`, `edit`, a patch and a shell command: denied. Ordinary text in the same places and secrets-like text elsewhere: let through.
   In the real app seven ways: `create`, `edit`, and five commands (`Set-Content`, `>`, `>>`, `Out-File`, `[IO.File]::WriteAllText`). Experiment 215 failed because Claude Code compares a hook's filter with a command without its `> file`; Copilot's hook file filters by the tool's name only, and this shows that it is enough. Each tool the app offers that runs a command has to be among those names.
4. **other work**: tool calls that have nothing to do with the notes. Denied: 0.
5. **time**: the milliseconds one guard start adds to a tool call, median of 10, in both shells.
6. **bad days**: scripts not allowed to run (the policy `Restricted` or `AllSigned` set for this user), files marked as downloaded, a hook that gets no input or a broken one. Denied: 0, and the start says in one line that the scripts do not run.
7. **no doubles**: with the notes hook of `agents on copilot` in place, each note is there once.

SEED 2401, 2402 and 2403, not used before, each in both shells, on GitHub's Windows Server 2025 only: nothing of this change runs on another system. The app part runs once more for 5.1 with PowerShell 7 taken away. On Ubuntu, macOS and the user's Mac only the script checks run.

The same conditions held in a trial with seeds 111 to 113 on 2026-12-22, on 0.2.131 with experiments 234 to 237. That run was not planned on `main` first, so it decides nothing here.

## What follows, fixed beforehand

**Released in 0.2.132** if all of these hold in every run, in both PowerShell versions where the part runs in both:

1. start: 4 of 4 in v, each exactly once, and in the real app.
2. save: 5 of 5 in v.
3. guard: v denies every made-up secret that the port's guard denies when the same text comes in Claude Code's form, 0 misses; and 0 false alarms on the ordinary texts. In the real app 7 of 7 ways are denied, and no tool that runs a command is left out.
4. other work: 0 denied in v.
5. bad days: 0 calls denied in v, and the line is there when the scripts cannot run.
6. no doubles: every note once.
7. time: one guard start per tool call, and what v takes longer than one start in r is at most 150 ms, as the median of the three seeds, for each PowerShell version.
8. Claude Code: every check that passes in r passes in v (`dev/check.py`, `dev/test_windows.py`, `dev/test_windows_app.py`), and its hook file is unchanged.

9. resumed: a chat goes on after VS Code was killed and opened again, with the notes and the rules in it once each. When VS Code asks "Session Open in Another Process", the driver takes the chat over, as a person would.

Changed on 2026-12-22, each before the counted run it is used for: condition 9 is new, see "The chat that did not go on" in `results.md`; condition 3 asks for seven ways in the app instead of three, because of experiment 215; condition 7 takes the median of three seeds, the rule for all experiments since that day.
The others are as they were written before the variant.

One failure: not released, and the part that failed is named. The owner has asked for several changes in one version, so this one comes out together with the others of the same run; what stands on one that failed is left out and tested again.

## What this cannot show

- What a real model in Copilot makes of the start text: whether it saves when it should, and stays quiet when it should not. That needs a subscription.
- The owner's laptop: its policies, its virus scanner, its PowerShell.
- The older Local session kind of VS Code, which is to go in February 2027: its input form is tested by script, not in the app.
- Clicking through the Plugins page. The request behind it is what is tested.

## Result

Run on GitHub's Windows Server 2025 (run 51152871478), after the plan was pushed (`data/e240_copilot_on_windows.json`). In VS Code's own Copilot, with a stand-in for the model, a new chat had the rules, the notes and the way to save once each in 6 of 6 runs with v (0 of 6 with r). 72 of 72 facts were saved and read back. Of 42 ways to write a made-up key into the notes 42 were denied (r 30), of 360 made-up texts none was missed and none refused by mistake. None of 36 other calls was denied. A chat went on after VS Code was killed, in 6 of 6. Script checks: 1235 on Ubuntu, 1227 with bash 3.2, 1172 on Windows.

Every condition holds: released in 0.2.132. Together with experiments 234, 235, 236, 239, 241, 242, 243, 244, 245, which were tested side by side with it: the owner has asked for several changes in one version.
