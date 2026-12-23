# Texts for the release

## CHANGELOG.md

**On Windows, notes that end in "à" and some other letters are whole again.**

- **What was wrong.** In Git Bash the last letter was cut in half when it ends in a certain byte, as "à", "נ" and some Chinese letters and emoji do. The note was saved right, but the change log, the answers and the list of changes showed it broken.
- **Worse:** if you had switched saving off in a repo whose folder ends in such a letter, notes were saved there all the same. A sync folder or company folder with such a name was not found.
- **Now** the letter stays whole in all these places. Old lines in the change log stay as they are.
- **The evidence.** Experiment NNN: 256 different last letters and 29 places, on Windows Server 2025, Ubuntu 26.04, Ubuntu 24.04 and macOS 15. Before, 20 of the places were wrong on Windows and none elsewhere; now none.

## docs/limits.md, docs/reference.md, README.md

No change.

## dev/IMPROVEMENTS.md, row 44, last column

Old: `| open |`
New: `| **done** in 0.2.N (experiment NNN): of the bytes 80 to BF only A0 was cut, in 20 of 29 places on Windows, a repo switched off among them; now in none, on all four systems |`

New row, found on the way (number as it comes):
`| NN | A password with "à" passes the secret guard on Windows | with no language set, Git Bash takes the byte A0 for a space, and the guard stops reading the value there: 4 of 4 made-up passwords with "à" passed, the same 4 with "é" were refused; Ubuntu and macOS refused all 8 (0.2.132, run 51196218645); found while building item 44 | the same answer with every letter, on all four systems, no harmless line more refused | open |`
