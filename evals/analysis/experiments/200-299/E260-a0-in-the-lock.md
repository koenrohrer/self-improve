# Experiment 260: a letter with the byte A0 in ask mode's lock, on Windows

**Counted:** r is `5212a981`, v is `ed9c2f46` (branch `side/stack-133b`, one commit per change), run from the joint state `fc0400c1`. Paths under `dev/drafts/own-lastbyte/` are paths there; the same files lie here in `E260-set/`, and what changes from r to v in `E260-variant.patch`. Counted side by side with the other changes of 0.2.133.

Written and committed, with the patches and the probe, before the counted run. Built on experiment 258 (`dev/drafts/lock-ways`), which has to be in first.

## Question

With no language set, `=~` in Git Bash looks at single bytes and takes A0 for a blank. "à", "נ", some Chinese letters and some emoji hold that byte. In ask mode the lock reads a shell command and refuses it when a line the user told, or the record of the session, would be lost. A path ended for it at such a letter. Can that be closed without a harmless call refused that went through before?

## Arms

- **r:** the plugin of commit 5212a981 on `side/stack-133b`, which holds one commit per change of 0.2.133 on top of 0.2.132. **v:** the commit behind it, ed9c2f46, which changes `lib/own.sh` only.
  - The command is read once with A1 in the place of A0 ("à" as "á"), in Git Bash only, before any pattern sees it; so is the name of the note it is compared with. Both are judged, never shown or run.
- `own_has` cuts the end of a told line in the same way; that is repaired in `side/lastbyte-1` (item 44) and left out here.
- `win/own.ps1` works on letters, not on bytes, and is not changed.

## Seen before the plan

Two trial runs on GitHub (51214492449 with seed 9201, Windows; 51216333331 with 9202, Windows, Ubuntu and macOS) with the same counts. On Windows with no language set:
- r let 50 of 400 calls through with A0 that it refused with A1: a note removed by way of a variable, and the record written to by `>>`, by a variable, by its folder in a variable and by its id in a variable, each in 10 of 10. v let none through.
- r refused 52 of 280 harmless calls for the letter alone, all on a file of the same name in another folder (`cp`, `rm`, `sed -i`, `tee`, `mv`). v refused none of them, and none that r let through.
- Two harmless forms, 20 calls, are refused in both arms with every letter: a save that begins with `cd /srv/café &&` or `X=café` and whose text names a command that would remove a note. Not the same fault, and not touched.

With C.UTF-8 on Windows, and on Ubuntu and macOS: r and v the same, nothing through. The user's answers: the same in both arms with "à" and "á" everywhere, so nothing was changed there.

Time, v less r: on Windows between 0.4 ms less and 2.9 ms more for a short call, at most 18.7 ms more on 1.8 to 2.3 s for 40 KB; on Ubuntu at most 0.2 ms more for a short call; on macOS between 0.8 ms less and 0.6 more, and 24 ms more on 616 for one of the two of 40 KB, where nothing is different but one more test.

The three new checks fail with r on Windows and pass with v; on Ubuntu they pass with both.

## The measurement was changed before the count

Written on 2026-12-22, before any counted seed was used. The limits and the median of the three seeds are as they were.

- **The first trial said NO to condition 4** (run 51228316915, one seed, macOS): a save took 1.5 ms more (29.6 and 31.1). Three more seeds on macOS (run 51232304840) said NO as well: 0.8, 8.7 and 1.9 ms more for a save, and 2.0, 1.8 more and 2.5 less for a French command that reads a note.
- **Why it was changed:** on macOS v does one test more per call than r and nothing else. With r, v and a copy of r in turn, 126 times each on three machines (run 51232676934), a save took v 1.2 ms more and **the copy of r 1.1 ms more**, so r misses the limit against itself. With 21 pairs and three seeds that happens in 20 to 27 of 100 counts for each of the three slower short calls on macOS, on Windows and Ubuntu in none.
- **What is new:** r and v take turns as before, but the difference is taken inside each pair, and the median of these differences counts, not the difference of the two medians. A machine that is slow for a while slows both calls of a pair. 301 pairs for a short call in place of 21; those of 40 KB keep their 21, as their limit is 10%.
- **Two controls with the new way** (run 51236586980, three seeds on each system, decided by `judge.py`'s own function): r against a copy of r holds in all 18 cases (6 calls, 3 systems) (at most 0.08 ms for a short call, 0.6% for those of 40 KB). r with a real delay inside the timed call fails in all 18 cases (6 calls, 3 systems). The delay is 2 ms, on Windows 7, where the limit is 5; for calls with a limit of 10% it is 15%.
- **The second trial** (run 51236373674, seeds 9231, 9232 and 9233): all five conditions hold. v refused 400 of 400 everywhere, r 350 on Windows with no language. v less r, the most on Windows, Ubuntu and macOS: 0.08, 0.03 and 0.15 ms for a short call, 0.9, 0.3 and 1.4% for 40 KB. With r on Windows the three new checks fail, with v none on any system (run 51228316915).
- The trials ran on 2e38a079 and a25fd684. The commits above came later: the same patch, and an r that differs in two lines of `hooks/win/si.ps1`, which no part of the probe runs.

## Counting

`probe.py`, per seed, with no language set and with C.UTF-8, every call through the whole hook in a made-up home folder:
- 40 commands that lose something: 25 a note, 15 the record. Each with five pairs of letters (one that holds A0, the next one, which holds A1: Latin, Hebrew, two Chinese, emoji), in a home folder with the letter within its name and at its end: 400 calls per letter.
- 28 harmless commands in the same way: 280 calls per letter.
- 16 messages of the user's with "à" and "á": may the line be changed after them?
- The time of six ordinary calls, 301 pairs each, 21 for those of 40 KB.

Seeds 9211, 9212 and 9213, which no trial used, on Windows Server 2025, Ubuntu 26.04 and macOS 15. The new checks run once with r on Windows and once with v on each of the three. The jobs are in `run.yml`; `judge.py` applies the conditions.

## What follows, fixed beforehand

**Released in 0.2.133** if all of these hold in every run:
1. lock, v: "refused with A0" is all 400, nothing is "passed with A0 alone";
2. lock, v: "harmless, refused by v, not by r" is empty, and so is "another answer than r with A1";
3. answers, v: no other answer with A0, and as many changed with A1 as in r;
4. on each system the median of the three seeds' differences, v less r, is at most 1 ms for each short call (on Windows 5), and at most 10% for those of 40 KB;
5. the new checks fail with r on Windows and pass with v on all systems; the script checks pass; the count in the changelog is written with the release.

## What this cannot show

The commands are made up. Only GitHub's Windows was measured. What gets past the lock with plain letters (`dev/drafts/lock-ways/plan.md`) gets past it with these too.

## Result

Counted on 2026-12-22 and 2026-12-23 with the other changes of the version ([run](https://github.com/koenrohrer/self-improve/actions/runs/51245053330)), judged once with `judge.py`:

```
condition 1: yes, v refused at least 400 of 400; r on Windows with no language 350 to 350
condition 2: yes, 5040 harmless calls
condition 3: yes, changed after 6 to 6 of 16 messages, as in r
condition 4: yes, most, v less r: windows-2025 +0.26 ms (short), windows-2025 +0.7% (long), ubuntu-26.04 +0.02 ms (short), ubuntu-26.04 +0.1% (long), macos-15 +0.21 ms (short), macos-15 +0.4% (long)
condition 5: yes, with r 3 new checks looked for, 0 others fail; 46 jobs of the checks workflow, 0 complaints
ALL HOLD
```

Holds, but stood on experiment 259, which failed; counted again as 263.
