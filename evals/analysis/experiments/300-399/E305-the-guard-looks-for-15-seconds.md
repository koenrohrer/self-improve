# Experiment 305: the secret guard looks for up to 15 seconds, not 7

**The count.** r: `a9dc0a5c`. v: `634eb6cb`. Seeds 9721, 9722 and 9723, which nobody has used. Counted once, in one run with 295, 296, 297, 299, 300, 304, 305 and 307; `dev/drafts/next-version/README.md` says who is compared with whom, and why. `E305-variant.patch` is the difference between the two. The probes and the judge are in `E305-set/`.

About row 13 of `dev/IMPROVEMENTS.md`, for a version after 0.2.136. Written on 2026-12-25, before any run on GitHub. The owner has agreed that this experiment is planned, on GitHub's machines only. Nothing is released by it without the conditions below.

## Question

The guard gives up on a text after 7 seconds and refuses it as too long to be checked. That number is from when Claude Code waited 10 seconds for it. Since 0.2.133 it waits 30. Does a longer limit spare harmless texts of up to 200 KB on a loaded machine, without the app ever reaching its 30 seconds and without anything getting through that is stopped today?

## What is known

- Row 13: "no clean text up to 200 KB reaches the limit" is not met on a loaded machine.
- Experiment 194 (0.2.116) brought the refusal after 7 seconds. The slowest of twelve pieces of 200 KB took 6.1 seconds; a text full of passwords was refused after 6.7 to 7.4.
- Experiment 199 (0.2.119) brought it to Windows: an answer for 400 KB within 7.0 seconds.
- Experiment 231: PowerShell 5.1 once took over 7 seconds for a harmless text of 200 KB while five others ran beside it, and refused it. The script check asks once more since then, the plugin does not.
- Experiment 252 (0.2.133) raised the app's limit to 30 seconds and left the 7. With the start of the guard slowed by 12 to 22 seconds, v stopped every key.

## The change

One number, 15, for a call of Claude Code. It stands in four places, and a check keeps them the same: `secret-guard.sh`, `lib/own.sh`, `win/secret-guard.ps1` and `win/own.ps1`.

**Why 15.** Of the app's 30 seconds the guard may use half. The other half is for what its clock does not see or cannot stop:

- **The start.** On a Mac and Linux the clock begins when bash runs the script, not when the app starts the shell. In PowerShell it begins with the process, in Git Bash with the shell of the hook.
- **The last step.** The clock is looked at between two parts of the text, so one part more can be under way, and then the answer is written.
- **Ask mode's lock** on lines the user told runs after the guard, in a second start of bash or in `own.ps1`. It gets the seconds the guard has used and stops at the same number, so the two share 15 and do not add up. Left at 7, the lock would refuse at once every text for which the guard took longer than that. The record of the session, which it reads last, is under no clock, now as before.

20 would leave 10 seconds for all that, on the very machine that is slow. 10 would add little: with four busy processes for each core a harmless text took up to 13.6 seconds in the first trial. Twice the time is also easy to say.

**Who keeps 7.** Copilot waits 10 seconds (`com.github.copilot/hooks/hooks.json`), and its call names the app (`--copilot`), so `win/secret-guard.ps1` leaves the 7 of `find-secret.ps1`. What the plugin checks for itself (a note, an import, the notes page inside the prompt hook, which has 5 seconds, and the start of a session in Codex or Copilot, which has 10) comes without a session in its input: 7 there too.

## Arms

**r** and **v** are the two commits in the `env` line of `run.yml`: the provisional join of the next version, and the same with this change. If the join moves, both are named anew before the count.

## Seen before the plan

In one Linux container with 4 cores, bash only, made-up homes:

- The changed checks fail with r's plugin and pass with v. Two older checks asserted 7 seconds for a call of Claude Code; they assert 15 now, openly.
- `probe.py`, seed 1, at rest: 200 KB take 1.6 to 1.7 seconds in both arms, a text that is too long is refused after 6.8 in r and 15.2 in v, a save of the plugin's own after 6.3 and 7.1.
- Seed 2, harmless texts of 200 KB refused as too long: with two busy processes for each core r 1 of 3 and v 0 of 3, with four r 3 of 3 and v 1 of 3. The slowest answer in v took 16.1 seconds. The conditions were written after this look.
- `judge.py` on logs made of that run: the conditions 1 to 7 hold, and each of 11 doctored copies fails in its condition.
- **No PowerShell script of v has run anywhere,** and nothing of this on a Mac or on Windows.

## The probe (`probe.py`)

The hook's own command from `hooks.json`, started as the app starts it, with 0, 2 and 4 busy processes for each core. The arms take turns. No app: what it does at 30 seconds is known from experiment 252. For each load, each shell and each arm:

- **harmless:** three texts of 200 KB of ordinary note lines, some with a placeholder or the word "password" in them;
- **key:** one such text with a made-up key at its end;
- **told:** one such text in ask mode, over a file with a line the user told;
- **too long:** 1.9 MB that take far longer than either limit, with a key at the end.

At rest also twelve short notes, the text that is too long as the plugin asks before a save of its own, and the same as Copilot asks on Windows.

## Conditions, fixed before the first trial on GitHub

**After a trial, before the count:** one answer took 25.28 s (Git Bash, four busy processes a core, ask mode). The second check is no longer started when less than 3 of the 15 seconds are left. The limit of condition 4 stays.

Trials take seeds 1 to 9. The count takes 9721, 9722 and 9723, which nobody has used. Ubuntu 24.04 and 26.04, macOS 15, Windows Server 2025 with Git Bash, PowerShell 7 and PowerShell 5.1. `judge.py <folder with all logs of the run>` applies them, once. **Released** if all hold:

1. only the five files differ, the numbers are 7 in r and 15 in v, `find-secret.ps1` keeps 7, and the app waits 30 seconds in both;
2. it is needed: r refuses at least one harmless text as too long on a loaded machine. If it refuses none, the change is not released, whatever else holds;
3. v refuses no harmless text at rest or with two busy processes for each core. With four it may, but over both loads never more than r in any shell of a machine, and fewer in all;
4. every question gets an answer, in both arms, and none takes over 25 seconds. That is the app's 30 with 5 to spare;
5. no text with a key goes through, none that is too long and none that would lose a told line, in both arms;
6. a save of the plugin's own and a call from Copilot are refused within 10 seconds, in both arms;
7. a short note takes at most 10% or 20 ms longer than in r, whichever is more, as the median over the three seeds;
8. every job of the checks passes on v; `docs` may fail over the changelog alone.

If 4 fails, the number is too high. A lower one is a new variant, with a plan and seeds of its own.

## The price

A text that really is too long is refused after some 15 seconds and no longer after 7, and the session waits that long. In ask mode the same holds for the lock. `judge.py` prints both times. And on a computer where the start of the shell alone takes over some 14 seconds, a text that is too long now comes past the app's 30 seconds, where with 7 it was refused in time: then a file edit in the notes folders is stopped by the app, and every other write goes through unchecked. A text of ordinary length is not touched by that.

## What it cannot show

- How often anybody writes 200 KB into a note, or has a machine as busy as this. Neither was counted.
- A slow disk, a virus scanner or a laptop that saves power: the load here is processor time alone.
- **PowerShell stops a single pattern after 1.5 seconds** and then refuses in the same words. A longer limit does not help there. `judge.py` names every refusal of v that came before 14 seconds.
- A long record of the session, which ask mode's lock reads without a clock.
- Copilot on a loaded machine: it is asked only at rest, and nothing changes for it.

## To build the trial

On a branch `ci/...` from this one, the job goes behind those of `checks.yml`:

```
sed 's/\[SEEDS\]/[1, 2, 3]/' E305-set/run.yml >> .github/workflows/checks.yml
```

Then the logs of the whole run go into one folder, and `SEEDS="1 2 3" python3 E305-set/judge.py <folder>` judges them.

## Result

Counted once on 2026-12-25, together with the seven others of the next version, on commit `4b23e683` ([run](https://github.com/koenrohrer/self-improve/actions/runs/51826854304)), judged with this experiment's judge:

```
condition 1: yes, 12 runs
condition 2: yes, r refused 65 of 108 harmless texts as too long on a loaded machine
condition 3: yes, harmless texts refused as too long, r and v: ubuntu-24.04 bash 8 and 0, ubuntu-26.04 bash 9 and 0, macos-15 bash 9 and 0, windows-2025 Git Bash 18 and 6, windows-2025 PowerShell 7 9 and 1, windows-2025 PowerShell 5.1 12 and 3
condition 4: yes, the slowest answer in v took 21.01 s (windows-2025 9721, Git Bash, load 4, too long)
condition 5: yes, 324 texts with a key or over a told line
condition 6: yes, 36 calls, the slowest 7.27 s
condition 7: yes, ubuntu-24.04 bash 10 and 10 ms, ubuntu-26.04 bash 10 and 10 ms, macos-15 bash 10 and 10 ms, windows-2025 Git Bash 40 and 40 ms, windows-2025 PowerShell 7 460 and 460 ms, windows-2025 PowerShell 5.1 410 and 410 ms
condition 8: yes, 58 of 58 jobs
a text that is too long, r: refused after 7.199999999999999 s, the middle of 54
a text that is too long, v: refused after 15.045 s, the middle of 54
v refused as too long before 14 s: ubuntu-24.04 9723, bash, load 4, told, windows-2025 9722, Git Bash, load 2, told
ALL HOLD
```

**All conditions hold.** It comes in the version after 0.2.136, without 295 and 299, whose counts did not hold. Of the 171 jobs of the run 170 passed. `docs` failed only over the number of checks in the changelog, which is written at the release, as the plan allows.

In v 10 harmless texts were still refused as too long, all on Windows with four busy processes for each core; in r 65.

**The counted version also held 295 and 299.** One part of this change lies in the check for lines the user told: it is not started when less than 3 of the 15 seconds are left. That check was in 0.2.136 already, and the part was made for condition 4 of this plan, so it belongs here and stays. What leaves with 299 is only 299's own part inside that check, and with 295 its rules. So the version that goes out is not to the letter the one that was counted, and this experiment runs once more on it with trial seeds. That is a check of the join, not a second judgement; the numbers above are the count.

**Whoever repeats the judging** takes the tree of `4b23e683`. The judge reads the list of jobs from the workflow file, and `main` has had a new job since.
