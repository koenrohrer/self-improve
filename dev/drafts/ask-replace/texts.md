# Texts for the release (item 6), wording to adapt

Written against `side/next-base` (55798c4). NNN is the experiment, 0.2.R the version before, 0.2.N the new one, X and Y numbers of the counted run.

## CHANGELOG.md, new entry

## 0.2.N
In ask mode, a note you told Claude is now changed only after you have said yes. A script sees to it.

- **What was.** In ask mode Claude is told to ask first. In 2 of 108 test sessions it was too quick and replaced a line the user had told it, because the project said something else. It said so in the reply, but it had not asked.
- **Now** such a change is refused until you have answered: through the plugin's own command, by undo, and when Claude edits the file directly. Claude has to name your words, and the script compares them with your last message. A "no" or "leave it" is no yes.
- **What stays as it is.** "Undo that", "forget the note about ...", and requests copied from the notes page work without a further question. Notes Claude found out itself need no more than before. In automatic mode nothing changes. A line you have shared with your team still follows the team.
- **What it reads.** Claude Code's own record of the running session, on your computer. Nothing of it is saved or sent.
- **The evidence.** Experiment NNN on Windows Server 2025, Ubuntu 26.04, macOS 15 and the owner's Mac, three seeds each: of X made-up changes nobody had agreed to, none went through; of Y agreed ones, all did.
- **Not covered.** This stops a session that is too quick, not one that sets out to get round it: a shell can write a file in more ways than a script knows. A no in a language other than English, German or French may not be recognized. Changes from Codex, Copilot and Cursor have to name your answer too, but it cannot be compared there. Tests with real sessions come next.
- In ask mode, each time Claude writes to a notes file takes about 0.05 seconds longer, on Windows 0.1 to 0.3. Other requests are as fast as before.
- Script checks: (the usual line).

## docs/limits.md, a new line behind line 55 (the one that begins "- Skill upkeep in ask mode wrote nothing before your OK"); no old line changes

- In ask mode a line you told is changed or removed only after your answer (since 0.2.N, experiment NNN). A script compares the words Claude names as your answer with your last message in Claude Code's record of the session. By script, none of X made-up changes without an answer went through. Before, 2 of 108 sessions had replaced such a line unasked (experiments 83 and 84). It does not stop a session that means to get round it: one that quotes a yes that was about something else in the same reply, uses a program the hook does not know, or switches to automatic mode. Where Claude Code keeps no session record, and from other apps, the answer is taken as given.

## docs/reference.md

Line 78: after its second sentence ("In ask mode nothing is written without your yes."), add:

 Since 0.2.N a script also refuses to change or remove a line you told until you have answered.

## README.md

No change.

## dev/IMPROVEMENTS.md, row 6

Old: `| open; needs sessions on the owner's Mac |`

New: `| script part released in 0.2.N (experiment NNN): 0 of X unasked changes went through; the sessions are ready to run |`
