# Experiment 361: one undo takes back a whole import (row 97)

"Import my Cursor rules" can save lines from several files at once. Each file was a change of its own in the history, so "undo that" took back the last file only.

## What changes

`variant.patch` and `checks.patch`, on the join of 0.2.139 at `c6e526a1885e606dae9f3c42fc123d78074efbd1` with the variant of 360. All lines that one `import save` writes stand under one number in the history, as the lines of one save do already. One `undo` takes them all back, and undoing that brings them all back. When another session saves between two files of an import, the numbers can't be one; then the reply says that one undo is not enough and names those that are.

The form of the history stays the same, so older versions and PowerShell read it as before. PowerShell has no import, and its undo already takes back all lines of a number.

## Compared with saying so in the reply

The sentence alone ("one undo takes back the last file only; for all of it: undo 5, undo 4, undo 3") would be 2 lines of shell. The repair is 5, and the user gets what they asked for with one "undo that". The sentence is needed for the case with another session anyway, and is part of the 5. So the repair is the simpler one for the user and hardly larger.

**Its price:** the undo is all or nothing, as for every change. When one imported line was changed since, undo names it and takes nothing back until that change is taken back first. Until now the lines of the other files could still be undone. It goes into `docs/limits.md`.

## Seen before the plan

TRIAL361

## The count

One run for 360 and 361, on the same code: `run.yml` in this folder, once; see `dev/drafts/unshared-note/plan.md`. `probe.py` of this folder runs with seeds 36001 and 36002 on Windows (Git Bash), macOS and Linux, and `big.py` once in each of these jobs.

## What follows, fixed beforehand

It passes when all of these hold on every system and with every seed. `probe.py` judges 1 to 7.

1. v: after an import from 1 to 5 files one undo gives the notes files as they were, byte for byte, and the undo of that undo gives the import back.
2. b: the fault shows in every import that saved from two files or more, and in no other.
3. Everything else is the same in b and v: every byte and every reply, for saves, corrections, removals, undos, the history and imports from one file. For an import from several files all but the numbers in the history.
4. An import with a line corrected since: undo changes nothing and says so. With the correction taken back first it goes whole.
5. Another session saves between two files of an import, as a real race: the reply names the changes, those undos take back all of the import and nothing of the other session. When it names none, one undo is enough.
6. A history that cannot be written: the same notes and the same reply in b and v. Not on Windows, where making the link needs special rights.
7. Enough was seen: at least 8 imports from several files, 5 with a line corrected since, 3 with another session in between, 3 into a new file and 3 into the repo's own notes. If only this fails, the run counts for nothing, and a new seed needs a new plan.
8. The undo of 200 lines from 5 files takes at most 30 seconds (`big.py`), because after a minute another session may take the lock over.
9. The script checks, as condition 8 of 360.

If one fails, 361 is not released and row 97 stays a named limit. It is judged once, with the same rules for jobs that GitHub ends and for one of the two passing alone as in the plan of 360.

## Not tested, and what stays open

- Imports saved with an older version keep their separate numbers: there one undo still takes back one file.
- An undo of an import into a repo without notes leaves the new `CLAUDE.local.md` there, empty of notes, as before.
- Whether Claude passes on the sentence about another session: no model takes part.
- A user's own Windows computer.
