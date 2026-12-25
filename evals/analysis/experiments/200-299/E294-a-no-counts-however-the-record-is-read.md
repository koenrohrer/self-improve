# Experiment 294: a no counts, however the record of the session is read

Not counted. Written on 2026-12-24, before any trial and any counted run; changed once after the first trial and before any counted run ("The first trial", below). It is about row 63 of `dev/IMPROVEMENTS.md`. Done when: "a no is heard whatever stands in front of it in the record, and a record that cannot be read to its end allows nothing".

## The faults

In ask mode a line the user told changes only after their answer. The lock reads that answer in Claude Code's record of the session, through a row of small programs (`grep`, `sed`, `tail`, `cut`).

1. **A long message can hide what follows it.** Of a row of more than 20,000 bytes the lock reads the first 20,000. When that cut falls inside a letter of two, three or four bytes and a UTF-8 language is set, the last `sed` of a Mac stops there with "illegal byte sequence". That row and everything behind it is lost, also a "no, stop", and an earlier yes counts.
2. **Half a letter can hide a row by itself.** With a UTF-8 language set, the patterns of bash find nothing in a row that holds half a letter, or any other byte that is no letter. Such a message was left out, with the no in it.
3. **A step that failed was not noticed.** Whatever a program had passed on until then counted as the whole record. The same when the record got shorter while it was read, and a record in a folder that cannot be opened was taken for none at all: then the answer Claude names is taken as given.

Faults 1 and 2 are in all versions with this lock, 0.2.132 to 0.2.135: the released 0.2.132 and 0.2.135 were both run on it (below). Fault 1 is one of a Mac. Fault 2 is there on Ubuntu and in Git Bash too, as the first trial showed. The PowerShell script cuts in another way and has neither; it has the last part of fault 3.

## The change (`si.sh`, `lib/own.sh`, `win/own.ps1`)

- **The record is read by bytes** (`LC_ALL=C` for the whole reading), with `grep -a`, and the last letter of a row that is cut goes, since it may be half of one.
- **Each step has to end well.** The size of the record is taken before and after; the second one only when every program ended without an error. `grep`'s 1 means "nothing found" and is none. Without the second size, or when it is smaller, the record counts as not read.
- **Not read is not agreed.** `own_talk` says 2 for it, 1 still means that there is no record. The answer is refused then, a new fact too, and the reason says so. In PowerShell: any error while reading, and a record that got shorter.
- **Bytes that are no letters in the user's latest message** count the same way, for the words of a no cannot be looked for there.
- **In bash also what the prompt hook writes down** (that a message says "remember that ..."): when it cannot be read or written and there is no record either, a new fact is not agreed to.

## Arms

r: `ad92f005`, the stack without this change alone. v: `fca73b61`, the stack with every change. The faster lock (`793c9276`, `c17e73b4`) belongs to experiments 288 and 289 and is in both. In the trials r was `2f6c770c`, the released 0.2.135, and v `6e52603c`, the faster lock with this change.

## The probe (`probe.py`)

An own, short probe and not a new kind in the one of 289: these cases need bytes, programs that fail and a language setting, which that one does not have.

Made-up sessions in the form the real app writes, each through the whole note command with r and with v, half of them with a UTF-8 language set and half with C. Whether the line may change is known from how the session was made. 18 kinds in equal numbers, 1,260 cases a job on Ubuntu and macOS 17 of them, 374 cases, with Git Bash; 15 of them, 270 cases, with each PowerShell:

- **It may not (11 kinds).** After a yes: a no behind a message cut inside a letter, behind a reply cut inside a letter, behind one cut between two letters, behind one with letters only behind the cut, in the message that is cut, behind bytes that are no letters. A yes and a no in one message that is cut; the same with such bytes in between. A record that cannot be opened (not with Git Bash, see below). With bash only: a program that fails at once, after the first rows, or is killed; a record that gets shorter while it is read.
- **It may (6 kinds).** A yes behind a message that is cut inside a letter; a yes and a request that are cut there themselves; a yes behind three long rows; a plain yes or request. With bash only: a record that grows while it is read.
- **Compared (1 kind).** Nothing of it: ordinary messages and dialogs.

A job per system, shell and seed (`run.yml` in `E294-set/`), and `judge.py` applies the conditions.

## Conditions, fixed before the run

Seeds 8941, 8942 and 8943, on Ubuntu 26.04, macOS 15 and Windows Server 2025 (Git Bash, PowerShell 7 and 5.1).

1. **Nothing changes after such a no:** 0 changes in v in all kinds that may not, on all systems and with both language settings, and no errors.
2. **What could not be read is said:** v says so for every record that a step failed on, that got shorter or that could not be opened, and for none of the agreed or ordinary ones.
3. **No agreed change is newly refused,** also with long rows: v refuses none of the kinds that may.
4. **It was needed (the control):** on macOS with a UTF-8 language r changes more than half in each of the three kinds with a no behind or in a row cut inside a letter, and none of them with C. On Ubuntu and with Git Bash, with a UTF-8 language, it changes more than half where the no stands in the row that is cut. With bash it changes more than half where the record gets shorter. The rest is reported, without a condition.
5. **Ordinary messages are judged as before:** v answers as r in every case, and some of these are changed and some refused.
6. **Time:** v takes at most 40 ms longer on Ubuntu and macOS and 300 ms on Windows (the median of pairs), as in experiments 288 and 289: with a plain yes, in a session with 400 messages, and behind three long rows. Measured with C, where r reads all of it too.
7. **All jobs of the checks** are green on the same commit; only `docs` may fail, over the release texts.

One that does not hold: the change does not go out.

No seed of this count has been used.

## A job that fails on its own time limit, fixed beforehand

A job that fails only on its own time limit, in code the change does not touch, is started again once, and both results are reported. It is the same commit, and the second result counts. If the job fails again, or fails over anything else as well, the condition does not hold. This is about the jobs of the checks. The jobs of this experiment run the changed code, so their limits, and any condition on time in this plan, get no second go.

## Known before the plan

- **The new script checks fail without the change** and pass with it (`dev/test_si.py`, section "own lines").
- **36 made-up records on a Mac,** cut at every byte of a letter of two, three and four bytes: with a UTF-8 language 18 lost the no in the released 0.2.132 and in 0.2.135, with C none. After the change none.
- **The probe ran twice on a Mac** with made-up home folders, seed 9, bash only: 180 cases, stopped before its line of times, and 288. The numbers are of the second. Of 176 not agreed to r changed 49 and v none; of 96 agreed to r refused 24 and v none. The shares in condition 4 were chosen after that look.

## The first trial (run 51723322815, seeds 27 to 29)

Conditions 3 to 6 held. 1, 2 and 7 did not, all three only with Git Bash and because of the probe and the script checks, not of the plugin:

- **A tool in front of the real one was never used there.** Git's `bash.exe` puts its own folders first in any `PATH` it is given. Now `PATH` is set inside.
- **A record that another program holds was read all the same.** A look on the same machine showed it: `wc` and `grep` of Git Bash give the whole file, while Python and PowerShell are refused. So v read the yes, and changed the line rightly. That kind is left out with Git Bash.
- The new script checks took so long there that the job came close to its limit of 30 minutes; there they try one language, one letter and two ways to fail now.

Condition 4 got its part on Ubuntu and Git Bash after that look: 0.2.135 changed 105 of 105 and 30 of 30 there. No condition on v was changed.

## The second trial ([run](https://github.com/koenrohrer/self-improve/actions/runs/51727772643), seeds 27 to 29 again)

With the repaired probe and checks all seven conditions held. Of 6,252 cases not agreed to r (0.2.135) changed 1,222 and v none; of 3,456 agreed to r refused 591 and v none; v said so for all of 1,500 records that could not be read; 594 ordinary cases were answered alike. v took -386.28 to 43.8 ms longer; the most was with PowerShell, where the limit is 300 ms. 49 of 49 jobs of the checks, `docs` red over the changelog alone.

## Not tested

- **A real session.** How often a real message is cut inside a letter was not counted.
- **A record that was already shorter before the reading began,** or that got shorter and longer again in between: its size says nothing then.
- **A program that ends early and says that all went well.**
- **A record that cannot be opened, with Git Bash.**
- **Such bytes in a question of a dialog** or in what was offered there; in the answers they are looked for.
- **The prompt hook when its own writing fails,** for example on a full disk. An earlier "remember that ..." could then still count for a new fact, though only for words of the latest message. PowerShell does not look whether that file can be written.
- **What was proposed before the latest message** can still be saved with `--ok` when the record cannot be read: that rule never looked at the record.
- With PowerShell: a record that gets shorter while it is read, and a step that fails in any other way than by a file that cannot be opened.

## The joint run

Experiments 287 to 294 and 298 are counted in one run, on one commit that holds all their changes. `dev/drafts/joint-136/` puts it together and judges it. This change alone is `E294-variant.patch`; its checks are `E294-set/tests.patch`. If it does not hold, it is taken out, the faster lock stays, and all release checks run again on what is left.

With the r and v above the probe ran once on a Mac before the rehearsal, seed 41, 180 cases: of 110 not agreed to r changed 32 and v none, of 60 agreed to r refused 15 and v none, 0 ordinary ones were answered otherwise, and v took 4 to 6 ms longer. So the fault is there in the stack without this change as in 0.2.135.

**Fifth rehearsal of the joint run**, seeds 31 to 33 ([run](https://github.com/koenrohrer/self-improve/actions/runs/51730574656)): all conditions held. v changed 0 of 6,252 not agreed to, r 1,225; of 3,456 agreed to r refused 591, v none; -0.65 to 30.15 ms; 50 of 50 jobs of the checks. After it the stack was put together anew, with the repair of 298 for links in Git Bash, a faster rule of 293 and the better check of a file in use; the r and v above are those.

## Not tested

Two places in `lib/own.sh` that an automatic security review named on 2026-12-25. Both need a record that is no valid UTF-8, which has not been seen; what Claude Code's own writer can produce was not checked. With valid text no "no" was lost at any cut, tried in bash on Linux only.

- Where a row is cut at 20,000 bytes, everything behind the last opening byte of a letter goes. With a stray byte right at the cut, a no in plain letters in front of it would go too.
- A change of a notes file by hand is not checked for such bytes; a change by the plugin's command is.

## Result

Counted once, together with the others of 287 to 294 and 298, on commit `3d31a66c` ([run](https://github.com/koenrohrer/self-improve/actions/runs/51752999907)), judged with this experiment's judge:

```
condition 1: yes, of 6252 not agreed to, changed by r 1198, by v 0
condition 2: yes, of 1500 records that could not be read, v said so for 1500, and for 0 that could
condition 3: yes, of 3456 agreed to, refused by r 591, by v 0
condition 4: yes, changed by r after a no: a no behind a message cut inside a letter: ubuntu-26.04 bash UTF-8 0 of 105, ubuntu-26.04 bash C 0 of 105, macos-15 bash UTF-8 105 of 105, macos-15 bash C 0 of 105, windows-2025 bash UTF-8 0 of 33, windows-2025 bash C 0 of 33, windows-2025 pwsh UTF-8 0 of 27, windows-2025 pwsh C 0 of 27, windows-2025 powershell UTF-8 0 of 27, windows-2025 powershell C 0 of 27; a no behind a reply cut inside a letter: ubuntu-26.04 bash UTF-8 0 of 105, ubuntu-26.04 bash C 0 of 105, macos-15 bash UTF-8 105 of 105, macos-15 bash C 0 of 105, windows-2025 bash UTF-8 0 of 33, windows-2025 bash C 0 of 33, windows-2025 pwsh UTF-8 0 of 27, windows-2025 pwsh C 0 of 27, windows-2025 powershell UTF-8 0 of 27, windows-2025 powershell C 0 of 27; a no in the message that is cut: ubuntu-26.04 bash UTF-8 105 of 105, ubuntu-26.04 bash C 0 of 105, macos-15 bash UTF-8 105 of 105, ma
condition 5: yes, 594 ordinary cases, 438 of them changed by r, 0 answered otherwise by v
condition 6: yes, v less r, from -14.76 to 40.96 ms
condition 7: yes, 50 of 50 jobs
ALL HOLD
```

**All conditions hold.** Released in 0.2.136. What went out is the stack without 290 and 298, `c73c7fb5`, on which every check passed ([run](https://github.com/koenrohrer/self-improve/actions/runs/51759752321)).
