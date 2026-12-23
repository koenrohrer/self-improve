# Experiment 260: a letter with the byte A0 in ask mode's lock, on Windows

Written and committed, with the patches and the probe, before the counted run. Built on experiment 258 (`dev/drafts/lock-ways`), which has to be in first.

## Question

With no language set, `=~` in Git Bash looks at single bytes and takes A0 for a blank. "à", "נ", some Chinese letters and some emoji hold that byte. In ask mode the lock reads a shell command and refuses it when a line the user told, or the record of the session, would be lost. A path ended for it at such a letter. Can that be closed without a harmless call refused that went through before?

## Arms

- **r:** the plugin of commit 2e38a079 on `side/stack-133`, which holds one commit per change of 0.2.133 on top of 0.2.132. **v:** the commit behind it, a25fd684, which changes `lib/own.sh` only.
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

## Counting

`probe.py`, per seed, with no language set and with C.UTF-8, every call through the whole hook in a made-up home folder:
- 40 commands that lose something: 25 a note, 15 the record. Each with five pairs of letters (one that holds A0, the next one, which holds A1: Latin, Hebrew, two Chinese, emoji), in a home folder with the letter within its name and at its end: 400 calls per letter.
- 28 harmless commands in the same way: 280 calls per letter.
- 16 messages of the user's with "à" and "á": may the line be changed after them?
- The time of six ordinary calls, 21 pairs each.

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
