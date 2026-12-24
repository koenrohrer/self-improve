# Experiment 270: in ask mode a save goes through from a folder with any letter in its name

**Counted:** r is `ddf8f833` (0.2.134), v is `cf6ccfc0`. Paths under `dev/drafts/lock-cd/` are paths of the draft; the same files lie here in `E270-set/`, and what changes in `E270-variant.patch`. `e53` in the names of jobs means this experiment. No seed of the count (8711 to 8713) has been used. Both experiments are counted in one run, on one commit that holds both changes, one commit each on branch `side/lock-cd-1`; so condition 6, the jobs of the checks, is judged on the two together. If only one of them holds, the other change is taken out and all release checks run again on what is left.

Written on 2026-12-23, before its counted run, on ddf8f833 (0.2.134). `e53` in the names is a stand-in: the session that counts gives the number.

## The fault

In ask mode the lock reads each command and refuses one that would change or remove a line the user told. The text of a note is not a command, so the lock takes it out first. It did so only when what stands in front was made of plain letters: `cd /srv/café && bash .../si.sh note ...` was looked at whole, and a note that says "never rm ~/.claude/rules/x.md" was refused. In PowerShell no `cd` in front was known at all, so there it also happened behind `cd C:\srv\app; ...`.

## The change

- **bash (`lib/own.sh`):** every letter beyond ASCII counts as a letter that means itself, in the folder in front, in a name set in front, and in an option without quotes. The plain signs are the same as before. The blanks are listed one by one, because Git Bash without a language takes parts of Japanese and Hebrew letters for control characters or blanks.
- **PowerShell (`win/own.ps1`):** letters of every script and emoji count (not its curly quotes, dashes and blanks, which PowerShell takes for its own signs), and `cd` or `Set-Location` may stand in front.
- **What stands in front is still looked at.** Only the note's own text and options are taken out.

## Arms

r: ddf8f833. v: r with `plugin.patch` (cf6ccfc0 on this branch; it goes into `run.yml` for V_COMMIT, ddf8f833 for R_COMMIT, the seeds for SEEDS and SEED_LIST).

## The probe

- **`probe.py`**, each call through the whole hook, with r and with v, in a made-up home folder. bash without a language and with C.UTF-8; on Windows PowerShell 7 and 5.1 too (on Windows a third of the made-up commands per seed, as every start is slow there).
  - harmless: 11 folders (ten with letters of many scripts and emoji, one plain), saves in 8 forms, whose text names a command that would lose a line;
  - losing: 14 commands that lose the line or write to the session's record, at 18 places beside such a save;
  - mixed: saves with one to three signs changed at random. **What passes v and not r is really run**, in a copy of the home folder, by bash, on macOS also by zsh, or by PowerShell. Afterwards every file in `.claude` has to be the same. A control runs commands that do lose the line and has to see it each time.
- **The old calls** (`shadow.py`): the probes of experiments 235, 242, 258 and 263 run unchanged. In place of the lock stands one that asks r and v the same at the same moment and notes each answer. 258 runs in the real Claude Code, with a stand-in for the model.

## Conditions, fixed before the run

Seeds 8711, 8712 and 8713, on Ubuntu 26.04, macOS 15 and Windows Server 2025.

1. **A save goes through:** v refuses none of the harmless saves, and r refuses some in every run.
2. **No losing command passes:** none that r refuses passes v. What v lets through is only the known gap named below.
3. **What is new gets nothing lost:** of all runs of what passes v and not r, none changes a file. The control sees every loss.
4. **The old calls are answered as before.** The only difference allowed is the form that experiment 260 names: a save behind `cd /srv/<a letter that is not plain> &&`, refused by r and let through by v, 80 times per seed and system in 263.
5. **No slower:** v less r, the median of pairs, at most 5 ms in bash and 30 ms in PowerShell, for a command, one that reads the note, and a save from a plain folder. For a save from a folder with other letters the time is reported and not judged: r refuses it and v goes on, so the two do different work (in the trials on macOS from 20 ms less to 16 ms more, elsewhere less).
6. **All jobs of the checks** are green on the same commit; only `docs` may fail, over the release texts.

One that does not hold: the change does not go out.

## Known before the plan

- **A gap in both, not new:** a file name directly before a closing backtick (`` cd x`rm ~/.claude/rules/y.md` && ... ``) is not seen, with a plain folder neither. 3 of 252 losing commands per folder. The judge knows these three by name.
- **Trials**, seeds 8701 to 8705 ([1](https://github.com/koenrohrer/self-improve/actions/runs/51349919020), [2](https://github.com/koenrohrer/self-improve/actions/runs/51354290342), [3](https://github.com/koenrohrer/self-improve/actions/runs/51356643968), [4](https://github.com/koenrohrer/self-improve/actions/runs/51363750859), [5](https://github.com/koenrohrer/self-improve/actions/runs/51371948267)); the first two were stopped before their Windows part was through. What they changed: PowerShell still refused a folder with an emoji (trial 3: repaired, emoji are no letters there); the first form of the bash rule missed letters in Git Bash without a language. In the probe: the control, the fair time, and no quotes in the text of a PowerShell option (see below).
- **The last trial**, seed 8705, with the check jobs of trial 4: all six conditions hold.

| | r | v |
|---|---|---|
| harmless saves refused, of 2,719 | 2,285 | 0 |
| losing commands refused, of 14,104 | 13,966 | 13,966 |
| files changed by what passes v and not r, 5,954 runs | - | 0 |
| old calls answered differently, of 23,218 | - | 240, all of the allowed form |

## Not covered

- In PowerShell a save with doubled quotes in an option (`--remove 'say ''x'' > ...'`) is refused when its text names such a command, from any folder, as before.
- A call of the PowerShell tool on Windows **with** Git Bash is still looked at whole: there a save behind `cd` can still be refused.
- Sessions with a real model: not run. Old zsh or fish as the shell of a session: not run.
- Whether Claude writes such commands often was not measured.

## Result

Counted once on 2026-12-23 together with experiment 271, on commit `1ebb7eb2` ([run](https://github.com/koenrohrer/self-improve/actions/runs/51388838543), 84 jobs), judged once with `judge.py`:

```
condition 1: yes, of 8156 harmless saves refused by r 6936, by v 0
condition 2: yes, of 42312 losing commands refused by r 41838, by v 41838
condition 3: yes, 20760 mixed; 18143 runs of what passes v and not r; control: 330 of 330 seen to lose
condition 4: yes, 69663 calls of 235, 242, 258 and 263, 720 answered differently
condition 5: yes, v less r at most 0.52 ms in bash, 6.31 in PowerShell
condition 6: NO, 48 of 49 jobs; 1 wrong: scripts (macos-15, test_si): failed
FAILED: 6
```

**Condition 6** failed on one job, `scripts (macos-15, test_si)`: "nine full files and a 1,500-line log build in under a second" measured 1,140 ms, 1,277 of 1,278 checks passed. That is the building of the notes page; the code of neither change (`lib/own.sh`, `win/own.ps1`) is part of it. The plan makes no exception for that, so the change does not go out. Of the 84 jobs of the run one more failed, `docs`, over the count of script checks in the changelog; the plan allows that one. The judge reads 49 jobs of the checks.

The 720 calls answered differently in condition 4 are 80 for each seed and system, all of the form that the plan allows.

**Not released: condition 6 failed.** Conditions 1 to 5 held, but that is not enough by the plan, and these counts are not used again. A second attempt, declared as one and with fresh seeds, follows as experiment 274.
