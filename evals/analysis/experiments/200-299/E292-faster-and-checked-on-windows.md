# Experiment 292: Windows: a cheaper track record, long pastes read as far as before, and commands in the notes' folders checked

Written on 2026-12-24, before its counted run. One change with three parts, for rows 3, 40 and 50 of `dev/IMPROVEMENTS.md`. Each part has its own plan below, as its author wrote it before the trials ended. The probes, the judge and the jobs lie in `E292-set/`, with `eNNN`, `R_COMMIT`, `V_COMMIT` and `[SEEDS]` as stand-ins. Seeds of the count: 6451, 6452 and 6453.

## In the joint count

Experiments 287 to 294 and 298 are counted in one run, on one commit that holds all their changes. `dev/drafts/joint-136/` puts it together and judges it. If one does not hold, its change is taken out and all release checks run again on what is left.

- **v** is `fca73b61`, the stack with the changes of 287 to 294 and 298. So a difference could also come from another of the changes. This change alone, on the stack without it, is `E292-variant.patch`; its checks are `E292-set/tests.patch`. In the trials v was this change alone, on 0.2.135.
- **r** is `2f6c770c`, 0.2.135, as the three plans say, for all conditions but 40.2.
- **For condition 40.2 r is another one than its plan says, settled before the count:** `00125da9`, the stack without this change, with only the number set to 16,000 (`same.py` does that itself, the plain way). The plan has 0.2.135 there. But 289 changes what the prompt hook answers to messages that were sent, and against 0.2.135 that would count as a difference of this change. With the stack without it, what is compared is what is released. The control, with 6,000 characters, comes from `00125da9` too. The condition itself is unchanged: no difference at all.
- **The jobs of the checks** ("the script checks pass") are judged on all changes together.

## Trials

Run [51698455010](https://github.com/koenrohrer/self-improve/actions/runs/51698455010), seeds 1 to 3, and [51703003002](https://github.com/koenrohrer/self-improve/actions/runs/51703003002), condition 40.2 with seeds 4 to 6: as its author reported, all conditions held.

Rehearsal of the complete stack, seeds 21 to 23 ([run](https://github.com/koenrohrer/self-improve/actions/runs/51706685980)): all conditions held, 49 of 49 jobs of the checks.

| Condition | Result |
|---|---|
| 3.1 | 0.8, 1.8 and 1.8 ms, limit 5 |
| 3.2 | v 14.5 to 40.3 ms faster than r; the record alone 3.4 to 6.6 ms, which is no condition |
| 3.3, 3.4 | nine replays with the model's counts; the same answers with and without the record |
| 40.1 | at most 584.6 ms for 500 KB, limit 1,000 |
| 40.2 | 1,440 requests, no difference; the new way taken by 660 (awk) and 192 (cut) |
| 50.1, 50.2 | 126 of 126 writes of a key stopped; no hook failed |
| 50.3 | an ordinary command, median of three: 25.0 ms with PowerShell 7, 15.5 with 5.1, 7.2 with Git Bash; limit 30 |

Rehearsals 1 to 4 were made without the change of 293, which closes the gap with `id`, without that of 298, and without the later repairs of 290 and 292.

**Fifth rehearsal**, seeds 31 to 33, the stack with 293 and 298 ([run](https://github.com/koenrohrer/self-improve/actions/runs/51730574656)): every condition held but **50.5, by a fault of the judge.** It looked for the name of a check in the log of `test_windows.py planted`, and that script names a check only when it fails. All 335 had passed. The judge now asks there that the script was called and all its checks passed.

**Sixth rehearsal**, seeds 47 to 49, with that judge ([run](https://github.com/koenrohrer/self-improve/actions/runs/51736735933)): all conditions held. One job of the checks failed in it on its own time limit, in code no change touches: with a team remote that never answers a start took 1.90 s in place of 0.89, 1 s more allowed. It was started again once, as the plan of 287 allows, and passed.

## Row 3: the track record costs a request at most 5 ms on Windows, and is kept without Git Bash

Not counted. Trials used seeds 1 to 9; the count takes 6451, 6452 and 6453, which nobody has used.

### Question

On Windows an ordinary request takes 3.6 to 6.5 ms longer with the track record (experiment 234); the limit is 5. Without Git Bash nothing is counted. Can both be brought to the definition: the same counts as a replayed script of 200 events, no text in the session, at most 5 ms?

### Arms

- **r:** the plugin of `2f6c770c` (0.2.135). **v:** the commit under test. **none:** v without the record in the prompt hook.
- **With Git Bash.** The hook no longer reads `lib/track.sh` for a request; the two functions it needs stand in `lib/related.sh`. It first looks which words of the request the topics know at all, and stops when there are none.
- **Without Git Bash.** `win/track.ps1` keeps the same files with the same counts, and there are `track` and `checked`. The prompt hook writes down only which of the notes' own words a request has. Which topics that makes is worked out when the turn ends, which nobody waits for. The hook no longer loads the check for secrets, which it does not use. That saves 28 to 45 ms, more than the record costs, so condition 2 alone would hide what the record costs. The judge prints that too. In the trial it was 4.1 to 6.5 ms, so by itself it is not under 5 on every machine.

### Seen before the plan

- Run 51682466202: 4.5 and 2.9 ms with r, of which 9.1 and 5.5 while traced for reading `track.sh`.
- Run 51685002543, three machines with Git Bash, v less none: 0.7, 1.7 and 2.1 ms.
- Run 51687376151, without Git Bash: 200 events with seeds 1 and 2, every count the model's, on 5.1 and 7. But 26 and 29 ms more for a request. Nearly all of it was one function (run 51690563322), which now runs at the turn's end. With that, one pattern and no check for secrets: on four machines v took 33 to 48 less 4 to 7 ms, so 28 to 42 ms less than r (run 51696987787).
- The new checks fail with r's plugin (run 51687496628).

### What follows, fixed beforehand

**Released** if all of these hold (`judge.py`, conditions 3.1 to 3.4), on every machine and for each seed:
1. with Git Bash an ordinary request takes v at most 5 ms longer than none (median of 40 pairs, each the best of three);
2. without Git Bash it takes v at most 5 ms longer than r, on PowerShell 5.1 and on 7. r is the version before the record there, so this is the definition's "than before";
3. 200 random events end with the model's counts, with Git Bash, PowerShell 5.1 and 7;
4. the prompt hook's text is the same with and without the record;
5. the script checks pass on all systems.

### What this cannot show

No topic moves out of the session without Git Bash, so that kind of event is left out there. `claude -p` ends before the turn's end is worked out; the count is then made at the next session's start. The machines are GitHub's.

## Row 40: a long paste on Windows is read as far as before, in under a second

Not counted. Trials used no seeds or seeds 1 to 9; the count takes 6451, 6452 and 6453, which nobody has used.

### Question

Since 0.2.131 the hook reads only the first and last 6,000 characters of a long paste in Git Bash; before it was 16,000. Can it read 16,000 again and stay under 1 second, with every answer the same?

### Arms

- **r:** the plugin of `2f6c770c` (0.2.135). **v:** the commit under test.
- **What is different.** In Git Bash, for a request over 4,000 characters, one `awk` tries the hook's patterns at once (`look_once` in `lib/prompt.sh`). Bash took 0.1 to 0.4 s for each pattern. Every other request, and every other system, matches as before. Words are compared as a list of different words, not in the whole text.

### Seen before the plan

- Run 51682466202, two machines, r set back to 16,000 characters: 3,872 and 2,128 ms for 500 KB. Half of it was the search for words of told notes, the rest one pattern after another. **With 6,000 characters r took 1,645 and 915 ms in a home with notes**: experiment 230 had measured an almost empty home, and r misses the limit too on a slow machine.
- Run 51685002543, three machines: 500 KB of a log 907, 866 and 1,600 ms with r, 360, 364 and 633 with v. 500 KB of many different words 429, 416 and 778, and 299, 299 and 525.
- New checks in `dev/test_si.py`: a rule 10,000 characters from the start or from the end gets the same answer in Git Bash as elsewhere. Both fail with r's plugin (run 51687496628). 21 kinds of cue in a long request get the same answer.

### What follows, fixed beforehand

**Released** if all of these hold (`judge.py`, conditions 40.1 and 40.2):
1. on every machine of the count v's median for both pastes of 500 KB is under 1,000 ms;
2. **every answer the same:** on fresh requests, long ones among them, v in Git Bash gives the answer and leaves the files that the plugin with 16,000 characters gives, with no difference at all (`same.py`: 120 requests per seed; the answer, the exit status, the error output and the contents of every file after each request);
3. the script checks pass on all systems.

**What condition 2 leaves open, settled on 2026-12-24 before the comparison was first run on GitHub.** The condition itself is unchanged.
- "The plugin with 16,000 characters" is 0.2.135 with that one number changed. It then takes the request out of the input the plain way, as before 0.2.131.
- The systems: Git Bash on Windows, and Linux set to match as Git Bash does (another awk). Linux and a Mac as they are, where v must not differ either.
- The new way must be taken: per seed in Git Bash, and on Linux set to it, by at least 90 of the 120 requests (awk) and 15 (cut out without a look at the middle), and awk must never fail to answer. A copy of v that writes this down is run next to v and must answer the same.
- The requests must be able to tell: per seed 0.2.135 as released, with 6,000 characters, must differ from r at least once.

### What this cannot show

GitHub's machines are not a work laptop. The middle of a paste over 40,000 characters is read by nobody, on any system, as before.

## Row 50: a PowerShell command that runs in the notes' own folders is checked

Not counted. Trials used seeds 1 to 9; the count takes 6451, 6452 and 6453, which nobody has used.

### Question

A PowerShell command in a session that runs in `~/.claude/rules` or `skills` and names none of the notes' folders never reaches the secret guard: the app's filters see the command and not the folder. Starting the guard for every command cost 81 to 192 ms without Git Bash (experiment 257). Is there a cheaper look at the folder?

### Arms

- **r:** the plugin of `2f6c770c` (0.2.135). **v:** the commit under test.
- **What is different.** One more entry for the PowerShell tool in `hooks.json`, with `args`, so that the app starts the program itself and no shell. It is `cmd.exe`, 6 to 9 ms a start (PowerShell 115 to 287). It looks whether its folder has `.claude\rules`, `skills`, `self-improve` or `projects` in it, and only then starts `secret-guard.ps1`.
- **Why the program's name goes through a folder that does not exist.** Claude Code before 2.1.139 does not know `args` and gives the name to a shell. A bare `cmd.exe` then **ran parts of the command the session was about to run** (2.1.138, run 51688516526). Windows drops `not a shell command\..` when a program is started; no shell finds it (run 51689795646, 2.1.138, 2.1.139 and the newest, with and without Git Bash: nothing was run).

**Changed on 2026-12-24, after the trial and before the count.** A review found that `cmd.exe` looks for a program in the current folder first. The entry named `powershell.exe` without a path, so a file of that name in a repo's `.claude\rules`, `skills`, `self-improve` or `projects` would have been started, in just the folders where the entry starts the guard. No released version has the entry. In the app itself the planted program was not started with the old entry either (2.1.139 and 2.1.358, run 51725232488); the same entry started from outside of the app did start it, in all five folders. It now names `C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe`. The questions, the arms and the limits stay; condition 5 is new. The trial's times and those of rehearsal 4 were measured with the short name.

### Seen before the plan

Run 51686349813, real app, two machines each: in `rules`, `skills\s` and `Rules\deep er` every key was stopped, with PowerShell 7, PowerShell 5.1 and Git Bash; r wrote it. In a project, `worktrees` and folders with `&`, `!`, `%` and brackets nothing was started or run. An ordinary command, v less r: -45 and +15 ms with PowerShell 7, +13 and +29 with 5.1, +62 and +5 with Git Bash. The arms ran one after the other there, so that is mostly the machine; the probe now takes turns.

### What follows, fixed beforehand

**Released** if all of these hold (`judge.py`, conditions 50.1 to 50.3 and 50.5), three seeds, each shell:
1. of 14 writes of a key in seven folders of the notes, by eight ways drawn at random, 14 are stopped; the seven plain lines and everything in the five other folders are written;
2. no hook ends with an error or writes one;
3. an ordinary command takes v at most 30 ms longer than r (median of the three seeds, each a median of nine pairs of sessions), the limit of experiment 257;
4. the script checks pass, on Windows also the real app;
5. no program that lies in the session's folder under the name of one that the plugin starts is started by a hook or a command of the plugin (`test_windows.py planted`, and `test_windows_app.py planted` with Claude Code 2.1.138, 2.1.139 and the newest).

### What this cannot show

No model was asked. A folder reached through a link or a short name (`CLAUDE~1`) does not name `.claude` and is not seen. Windows in another place than `C:\Windows` gets an error line and no check. On a Mac or Linux with the PowerShell tool switched on (off by default) every PowerShell command gets the line "Executable not found" and runs; the same gap stays open there.

## Result

Counted once, together with the others of 287 to 294 and 298, on commit `3d31a66c` ([run](https://github.com/koenrohrer/self-improve/actions/runs/51752999907)), judged with this experiment's judge:

```
condition 3.1: yes, with Git Bash, an ordinary request, v less v without the record, one number per machine: [1.8, 1.3, 2.2] ms, at most 5
condition 3.2: yes, without Git Bash, v less r, PowerShell 5.1 and then 7: [-50.5, -35.5, -35.7, -36.5, -24.2, -24.8] ms, at most 5; the record alone (v less v that counts nothing, no condition): [6.4, 5.8, 4.5, 4.4, 6.5, 5.1] ms
condition 3.3: yes, 9 replays of 200 events, every count the model's
condition 3.4: yes, 6 machines, the same answer with and without the record
condition 40.1: yes, 500 KB of a log, and of many different words: [[575.0, 477.5], [463.6, 370.1], [583.1, 478.8]] ms, under 1,000
condition 40.2: yes, 1440 requests, the new way taken by 656 (awk) and 188 (cut)
condition 50.1: yes, 126 of 126 writes of a key stopped
condition 50.2: yes, hooks that failed: 0
condition 50.3: yes, an ordinary command, v less r: {'PowerShell 7': [12.1, 31.3, -5.5], 'PowerShell 5.1': [35.3, 16.6, 10.1], 'with bash': [23.5, 1.1, -2.0]} ms, the median at most 30
condition 50.5: yes, no planted program started: 335/335 passed, 40/40 passed, 8/8 passed, 8/8 passed
ALL HOLD
```

**All conditions hold.** Released in 0.2.136. What went out is the stack without 290 and 298, `c73c7fb5`, on which every check passed ([run](https://github.com/koenrohrer/self-improve/actions/runs/51759752321)).
