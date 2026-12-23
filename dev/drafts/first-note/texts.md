# Texts for the release (only after the sessions)

Numbers in capitals come from the counted run.

## CHANGELOG.md

**"Remember that ..." now saves at once, also when the plugin asks before saving.**

- **What was.** After the install the plugin asks before every save. If you said "remember that we deploy from the release branch", it asked whether it may remember that.
- **Now** that sentence is your yes: the line is saved, the reply shows it, and "undo that" takes it back. The welcome tells you about it. From the install to a first saved note it takes three steps: install, open a session, say it.
- **Everything else is still asked first:** "fyi ...", "we always ...", a question, a sentence in a file. If you mention a second fact in the same message, only the one you asked to remember is saved. A line you told before is not replaced on the strength of it: if the two disagree, it asks.
- **The evidence.** Experiment 251, 20 sessions with Haiku, Sonnet and Opus on made-up messages, and 20 without this change: saved at once in REACHED of 20, without it in BEFORE of 20. In none of the 60 messages was something saved that nobody had asked for.
- **Not covered.** Other languages: there it asks as before. On Windows without Git Bash and in Copilot on Windows the welcome says the same, but it was not tested there. If you want to see a line before it is saved, say "fyi" instead of "remember that".

## README.md (898 words after it, 897 on da5403a6)

Old: `2. Run `/self-improve:doctor`. It checks the install and says what to do if something fails.`
New: `2. Say "remember that" and something Claude should always know.`

Old: `3. Work as usual.`
New: `3. Work as usual. Trouble? `/self-improve:doctor`.`

Old: `To approve every save, say "switch self-improve to ask mode".`
New: `To approve every save except "remember that ...", say "switch self-improve to ask mode".`

## docs/reference.md

Old: `Until you answer, the plugin asks before each save.`
New: `Until you answer, the plugin asks before each save, except when you say "remember that ...": that is saved at once.`

Old: `In ask mode nothing is written without your yes.`
New: `In ask mode nothing is written without your yes; since 0.2.133 "remember that ..." is one.`

Old: `every change is then shown and waits for your yes.`
New: `every change is then shown and waits for your yes. Only "remember that ..." is saved at once.`

## docs/limits.md, new line after "- Skill upkeep in ask mode wrote nothing before your OK"

`- In ask mode "remember that ..." is saved without a second question (since 0.2.133, experiment 251: in 20 stand-in sessions with 60 messages nothing else was saved; that does not show it never happens). It is noticed by its form, at the start of a message and in English: "remember that ...", "remember: ...", "remember we never ...". A question, "remember that time ..." and what holds for today only are proposed as before, and a line you told before is not replaced without your answer. On Windows without Git Bash and in Copilot on Windows no script looks at the form, and it was not tested. A sentence that has the form and means something else can be saved; the reply shows the line, and "undo that" takes it back.`

## dev/IMPROVEMENTS.md, row 27, last column

Until the sessions: `| working: 3 steps, checked by `dev/test_first_note.py`; loosens ask mode, so it waits for sessions |`
After them: `| **done** in 0.2.133 (experiment 251): 3 steps |`
