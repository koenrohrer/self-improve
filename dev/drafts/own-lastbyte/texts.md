# Texts for the release

Numbers in capitals come from the counted run.

## CHANGELOG.md

To the entry about the secret check and "à" (`dev/drafts/guard-lastbyte/texts.md`), one more point:

- **Ask mode's lock had the same fault,** in Git Bash with no language set. When the name of your home folder has "à" or such a letter in it, some commands that remove a line you told, or write to the record of the session where your answers are read, were let through: PASS_R of 400 made-up calls, now PASS_V. And a command on a file of the same name in another folder was sometimes refused for nothing: OVER_A of 280 harmless calls, now none (experiment NNN).

## docs/limits.md, docs/reference.md, README.md

No change.

## dev/IMPROVEMENTS.md

The row proposed in `dev/drafts/guard-lastbyte/texts.md` (ask mode's lock and a folder with "à"), last column:
`| **done** in 0.2.N (experiment NNN): on Windows with no language set PASS_R of 400 calls that lose a told line or write to the record went through, now PASS_V; harmless ones refused for the letter alone: OVER_A of 280 before, now 0 |`

New row, found on the way (number as it comes):
`| NN | A save refused in ask mode for the folder it is run from | when a save begins with cd /srv/café && (a letter that is not plain, without quotes) or with X=café in front, the lock does not see that the text behind it is only a note; if that text names a command that would remove a note, the save is refused. On all systems, with "é" as with "à" (run 51214492449); with quotes round the path it goes through | such a save goes through, and no command that loses a line does | open |`

## For the merge

- Built on `side/lock-ways-1` (d7dea187): merge that first, or with it.
- The three new checks stand in the middle of the section "in ask mode a line the user told ...", right before "outside ask mode nothing is refused".
