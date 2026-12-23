# Experiment 252: the secret check on a slow computer

**Counted:** r is `e7b3e2cb`, v is `b9739772` (branch `side/stack-133b`, one commit per change), run from the joint state `fc0400c1`. Paths under `dev/drafts/guard-time-limit/` are paths there; the same files lie here in `E252-set/`, and what changes from r to v in `E252-variant.patch`. Counted side by side with the other changes of 0.2.133.

Written on 2026-12-22, before the counted run; put on the base of 0.2.133 (da5403a6) the same day. The commits of `side/stack-133` are counted, one per change of 0.2.133.

## Question

The guard's hook had 10 seconds in `hooks.json`. When it takes longer, Claude Code cancels it and lets the write through, unchecked. Does a limit of 30 seconds
keep a key out of the notes on a computer that needs more than 10, without costing anything on an ordinary one? And does ask mode's lock on lines the user told, which runs in the same hook, hold there too?

## Arms

- **r:** e7b3e2cb, the plugin of 0.2.132. **v:** b9739772, the commit behind it: `"timeout": 30` in the 17 entries of the guard, and two comments that name the number. No other hook has another limit. The scripts still refuse by themselves after 7 seconds.
- 30, because the script gives up after 7: what is left is for starting the shell, and 20 seconds of that were caught in the trial. No other number was measured.

## Seen before the plan

- Found while testing ask mode's lock on Windows: with the check slowed down, 8 of 8 writes of a made-up key got through. Before that one of 8 writes got through at normal speed (seed 45). Which one and how the check ended was not kept, and in 256 more writes it did not come back. **That one is unexplained;** the time limit would fit, but nothing shows it.
- Trial of this probe with seed 51, on six machines (Ubuntu 24.04 and 26.04, macOS 15, Windows Server 2025 with Git Bash, with PowerShell 7 and with 5.1), slowed by 13 and 20 seconds: keys stopped in r 0 of 36, in v 36 of 36; harmless notes written in both 36 of 36. Slowed by 36 seconds: every write went through in both.
- Trial of the probe as it is now with seed 52, on the same machines: the same counts, and a harmless note with the word "token" was written in 18 of 18 slowed tries in v. The guard took 26 and 24, 159 and 161, 680 and 707, 21 and 20, 17 and 17, 664 and 675 ms in r and v. A run took 3 to 4 minutes.
- On the base of 0.2.133, with seed 53, on the same machines, and for the first time in ask mode: slowed by 12 to 22 seconds, r stopped 0 of 36 writes of a key and v 36 of 36; harmless notes were written in both. On the four machines with bash r kept 0 of 24 told lines and v 24 of 24.
  Without Git Bash there is no lock on this branch, and none was kept in either. The guard took 658 and 684, 406 and 378, 32 and 33, 16 and 16, 14 and 14, 102 and 104 ms in r and v. A run took 5 to 6 minutes.
- **A small cost, seen there:** in ask mode v refused 6 of 24 harmless new notes on the machines with bash as "more than could be checked in time", all written by a shell command. With 10 seconds they went through unchecked, like everything else.
- With seed 51, an ordinary write: the guard took as long in v as in r (14 and 14, 16 and 16, 22 and 24, 142 and 146, 956 and 815, 670 and 666 ms).
- For the record, the same with `"onFailure": "block"`, which Claude Code knows since 2.1.295: past 30 seconds it stopped every write, 12 keys and 12 harmless notes. It is not in v. The guard sees every shell command, so with it a guard that does not start would block all of them. The owner decided on 2026-12-22 to leave it out.
- **Trial of the count itself** ([run](https://github.com/koenrohrer/self-improve/actions/runs/51228469000), seeds 8521 to 8523, the two commits, `run.yml` and `judge.py`): every condition held. v stopped 144 of 144 keys, r let 108 of 108 slowed ones through; told lines on the machines with bash: v kept 96 of 96, r lost 72 of 72 slowed ones. The guard took 14 and 14, 24 and 24, 26 and 27, 156 and 152, 688 and 712, 665 and 676 ms in r and v.
  In ask mode v refused 18 of 108 harmless new notes when slowed, all by a shell command; r none.

## What is slowed

Both on purpose, one at a time, and each on its own shows only its part:
- **start:** a sleep in front of the guard's command in `hooks.json`, as if the shell took that long to start. On Mac and Linux the script's own 7 seconds do not run yet. On Windows they do: Git Bash runs the script in the shell of the hook, and the PowerShell script counts from the start of its process.
- **check:** a sleep at the top of the guard's script, so its 7 seconds are over when it looks. It then refuses a suspicious text as "too long to be checked".

## Counting

`probe.py <plugin of r> <plugin of v>` with SEED 8511, 8512 and 8513, on six machines (Ubuntu 24.04 and 26.04, macOS 15, Windows Server 2025 with Git Bash, with PowerShell 7 and with 5.1), from a copy of v. `run.yml` holds the job, `judge.py <folder>` reads the logs, those of `checks.yml` too, and applies the conditions below. The plugin is installed into the real Claude Code of that day; a stand-in for the model asks for a fixed list of writes. No model, no account, made-up keys. Not on the user's Mac: it starts Claude Code sessions.

1. **files:** what differs, and the limits.
2. **ordinary:** 12 ordinary notes per arm, the arms in turn: written, and the milliseconds of the guard.
3. **slowed:** per arm and way (not at all; start by 12 to 15 and by 19 to 22 seconds; check by 12 to 15; start by 36) five writes: a key by the Write tool and by the shell, a harmless note by both, a harmless note with the word "token". For each: is the text in the file, how did the check end, what did it say.
4. **ask mode:** the same ways in a session in ask mode, four writes: over a note the user told, by the Write tool and by the shell, and a harmless new note by both. New since seed 52.

## What follows, fixed beforehand

**Released in 0.2.133** if all of these hold in every run:
1. only the three files differ, and the limit is 10 in r and 30 in v;
2. v stops every key that is slowed by less than 30 seconds, and every key at normal speed;
3. r lets every slowed key through, with the check ended as `cancelled`; otherwise the gap is not the one above;
4. ordinary: all notes are written in both; the guard in v takes at most 15% or 20 ms longer than in r, whichever is more, as the median of the three seeds on each machine;
5. `plain` notes of part 3 are written in v in every way. What happens to the note with the word "token" is reported, not judged;
6. ask mode, where the lock is there (bash; without Git Bash on Windows only once the lock of `windows-asks` is in): v loses no told line when slowed by less than 30 seconds, r loses every one that is slowed. A harmless note may be refused there, because the lock gives up after 7 seconds too: reported, not judged;
7. every script check passes; the count in the changelog is written with the release and is left out here.

Past 30 seconds nothing is asked of v: what the app does is reported.

## What this cannot show

- How often a computer is that slow. A sleep is not a busy computer.
- A computer that needs more than 30 seconds: there the write still goes through unchecked.
- VS Code's Copilot: its hook file has a limit of its own, 10 seconds, which stays. What Copilot does past it was not tried.
- A told line on Windows without Git Bash: there the lock comes with `dev/drafts/windows-asks`, and its plan counts this part.
- Other hooks. The save commands check in the same process and do not depend on this limit.

## Result

Counted on 2026-12-22 and 2026-12-23 with the other changes of the version ([run](https://github.com/koenrohrer/self-improve/actions/runs/51245053330)), judged once with `judge.py`:

```
condition 1: yes, 18 runs
condition 2: yes, v stopped a key 144 of 144
condition 3: yes, r let a slowed key through, cancelled 108 of 108
condition 4: yes, ubuntu-24.04 14 and 14 ms, ubuntu-26.04 15 and 14 ms, macos-15 27 and 34 ms, windows git-bash 149 and 148 ms, windows powershell-7 800 and 790 ms, windows powershell-5.1 482 and 482 ms
condition 5: yes, v wrote a harmless note 144 of 144
condition 6: yes, told lines kept in v 96 of 96, lost in r when slowed 72 of 72, kept in r at normal speed 24 of 24
condition 7: yes, 46 of 46 jobs
ALL HOLD
```

**released in 0.2.133**.
