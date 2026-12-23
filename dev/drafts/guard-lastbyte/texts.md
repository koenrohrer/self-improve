# Texts for the release

Numbers in capitals come from the counted run.

## CHANGELOG.md

One line in the list: `- Security fix: on Windows a password with "à" or some other letters in it no longer gets past the secret check.`

### Security fix: on Windows, a password with "à" in it no longer gets past the secret check
- **What was wrong.** In Git Bash the check that keeps passwords and keys out of your notes stopped reading at certain letters: "à", "נ", some Chinese letters and some emoji. A password with one of them could be saved. This happened only where no language is set. In the memory of a project whose folder name has such a letter, nothing was checked at all, whatever the language.
- **Now** these letters are read like all others.
- **What you can do.** On Windows, run `/self-improve:doctor` once: it looks through what is already saved and names file and line, never the value.
- **What it costs.** Nothing you would notice: a call takes as long as before, and no harmless line more was refused.
- **Also repaired:** when the steps of a new skill are tried, and when the look back pairs a failed command with the one that worked, a command with such a letter in it is read to its end. Before, a script in a folder with such a name was run without a look at what is in it.
- **The evidence.** Experiment NNN on Windows Server 2025, Ubuntu 26.04 and macOS 15, three seeds each: of 78 made-up secrets with such a letter STOP_R were stopped on Windows before, now STOP_V. Of 215 harmless calls and 12,030 lines of real text with these letters none more was refused. The other systems never had the fault.

## docs/limits.md, docs/reference.md, README.md

No change.

## dev/IMPROVEMENTS.md

The row proposed in `dev/drafts/lastbyte/texts.md` (a password with "à" passes the secret guard on Windows), last column:
`| **done** in 0.2.N (experiment NNN): on Windows with no language set STOP_R of 78 made-up secrets with such a letter were stopped, now STOP_V; no harmless line more; also try-skill and the look back |`

New row, found on the way (number as it comes):
`| NN | Ask mode's lock and a folder with "à", on Windows | with no language set, Git Bash takes the byte A0 for a space. In ask mode F=/srv/voilàb/.claude/rules/x.md; rm "$F" is not seen as removing the note, and rm on a file of the same name in another such folder is taken for the note; 2 of 6 cases, in own_shell of own.sh (run 51206226010); found while building the guard's repair | the same answer with every letter, on all four systems | open |`

## For the merge

- Built on `side/guard-gaps-1` (63e02a44): merge that first, or with it.
- `side/lastbyte-1` (219e807b) changes other lines of `try.sh` and `dev/test_si.py`. The two merge without a conflict (tried with `git merge-tree`). Its constant `INK` and `SP` here do the same job from two sides (a sign that is no blank, the blanks alone); they can stay side by side.
