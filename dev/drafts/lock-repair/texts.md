# Texts for the release, wording to adapt

239 is a repair of 235 and 236, which are not released yet. So the changelog needs no "what was" for people: with all three in 0.2.132 nobody has met the faults.

## CHANGELOG.md, in the entry of 0.2.132, behind the lines for ask mode's lock (experiment 235)

- The lock was tried again before the release (experiment 239), and seven faults were repaired. It refused harmless notes that mention a `.env` file, it did not read all answers when Claude had asked several questions at once, and there were ways past it: a very long command, one hidden behind a note's text, and a home folder with a blank in its name.
- **Not covered.** When Claude asks several questions at once and you say no to one of them, a yes to a note is not taken; Claude has to ask about that note alone. When you say yes to one and "later" to the note, the script cannot tell the two apart.

If 235 comes out without 239, the "Not covered" of 235 needs this line instead:

- In ask mode a new note is refused when its text has `env`, `CLAUDECODE` or `agent-save` in it. Claude can put it in other words.

## docs/limits.md, at the end of the new line for ask mode's lock (texts of 235)

 With several questions in one dialog the script reads all answers, but not which question each belongs to: a no to one stops the change, a yes to another may pass for this one.

## docs/reference.md, README.md

No change.

## dev/IMPROVEMENTS.md, row 6, behind the text of 235

; seven faults of the lock repaired (experiment 239)

New, for later: tie each answer of a dialog to its question (`own_talk` and `own_asked` in `lib/own.sh`), so that a no to one question no longer stops a yes to another.
