# Texts for the release (only after the sessions)

Numbers in capitals come from the counted run.

## CHANGELOG.md

**"Remember that ..." now saves at once, also when the plugin asks before saving.**

- **What was.** After the install the plugin asks before every save. If you said "remember that we deploy from the release branch", it asked whether it may remember that.
- **Now** that sentence is your yes: the line is saved, the reply shows it, and "undo that" takes it back. The welcome tells you about it. From the install to a first saved note it takes three steps: install, open a session, say it.
- **Everything else is still asked first:** "fyi ...", "we always ...", a question, a sentence in a file. If you mention a second fact in the same message, only the one you asked to remember is saved.
- **The evidence.** Experiment NNN, 102 sessions with Haiku, Sonnet and Opus: saved at once in REACHED of 36; a note that nobody asked for in 0 of 60.
- **Not covered.** Other languages: there it asks as before. If you want to see a line before it is saved, say "fyi" instead of "remember that".

## README.md (895 words after it, now 895)

Old: `2. Run `/self-improve:doctor`. It checks the install and says what to do if something fails.`
New: `2. Say "remember that" and one thing Claude should always know.`

Old: `3. Work as usual.`
New: `3. Work as usual. Trouble? Run `/self-improve:doctor`.`

Old: `If you want to approve every save, say "switch self-improve to ask mode".`
New: `To approve every save except "remember that ...", say "switch self-improve to ask mode".`

## docs/reference.md

Old: `Until you answer, the plugin asks before each save.`
New: `Until you answer, the plugin asks before each save, except when you say "remember that ...": that is saved at once.`

Old: `In ask mode nothing is written without your yes.`
New: `In ask mode nothing is written without your yes; since 0.2.N "remember that ..." is one.`

Old: `every change is then shown and waits for your yes.`
New: `every change is then shown and waits for your yes. Only "remember that ..." is saved at once.`

## docs/limits.md, new line after "- Skill upkeep in ask mode wrote nothing before your OK"

`- In ask mode "remember that ..." is saved without a second question (since 0.2.N, experiment NNN: nothing else was written in 60 sessions that said something else; that does not show it never happens). It is noticed by its form, at the start of a message and in English: "remember that ...", "remember: ...", "remember we never ...". A question, "remember that time ..." and what holds for today only are proposed as before. A sentence that has the form and means something else can be saved; the reply shows the line, and "undo that" takes it back.`

## dev/IMPROVEMENTS.md, row 27, last column

Until the sessions: `| working: 3 steps, checked by `dev/test_first_note.py`; loosens ask mode, so it waits for sessions |`
After them: `| **done** in 0.2.N (experiment NNN): 3 steps |`
