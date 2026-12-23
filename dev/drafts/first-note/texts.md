# Texts for the release (only after the sessions)

Words in capitals come from the counted run: NUMBER is the experiment, VERSION the release.

## CHANGELOG.md

**"Remember that ..." now saves at once, also when the plugin asks before saving.**

- **What was.** After the install the plugin asks before every save. If you said "remember that we deploy from the release branch", it asked whether it may remember that.
- **Now** that sentence is your yes: the line is saved, the reply shows it, and "undo that" takes it back. The welcome tells you about it. From the install to a first saved note it takes three steps: install, open a session, say it.
- **The note command checks the yes.** Before, Claude alone decided whether you had agreed. Now a new note is refused unless it was shown to you before your latest message, or that message says "remember that ...".
- **Everything else is still asked first:** "fyi ...", "we always ...", a question, a sentence in a file. If you mention a second fact in the same message, only the one you asked to remember is saved. A line you told before is not replaced on the strength of it: if the two disagree, it asks.
- **The evidence.** A first form failed: in 4 of 60 messages Claude saved something nobody had asked for (experiment 251). With the check in the command, in experiment NUMBER, 20 sessions with Haiku, Sonnet and Opus on made-up messages, and 20 without this change: saved at once in REACHED of 20, without it in BEFORE of 20; an ordinary yes saved in YES of 8. In none of the 80 messages was something saved that nobody had asked for, also not after a no to a proposal (10 messages).
- **Not covered.** Whether you said yes or no to a line it showed you is still read by Claude, not by the script: any message after a proposal opens the command for it. Where Claude Code keeps no record of the session, a "remember that ..." lets any fact through. Other languages: there it asks as before. On Windows without Git Bash the rules are the same and were checked by script, not with a model; in Copilot on Windows nothing is checked. If you want to see a line before it is saved, say "fyi" instead of "remember that".

## README.md (898 words after it, 897 on daa20e62)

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
New: `In ask mode nothing is written without your yes; since VERSION "remember that ..." is one, and the note command refuses a new note without either.`

Old: `every change is then shown and waits for your yes.`
New: `every change is then shown and waits for your yes. Only "remember that ..." is saved at once.`

## docs/limits.md, new lines after "- Skill upkeep in ask mode wrote nothing before your OK"

```
- **In ask mode the note command checks for your yes, and cannot tell it from a no (since VERSION).** It refuses a new note that was not proposed before your latest message. But any message after a proposal opens it: "yes", "no", or something else altogether. Whether you agreed is read by Claude alone. In experiment NUMBER, DECLINED of 10 proposals were saved after a no, a "not now" or a change of subject; ten are too few to say that it never happens.
- **"Remember that ..." is itself the yes (since VERSION).** In 20 stand-in sessions with 80 messages nothing else was saved, which does not show that it never happens. It is noticed by its form, at the start of a message and in English: "remember that ...", "remember: ...", "remember we never ...". A question, "remember that time ..." and what holds for today only are proposed as before, and a line you told before is not replaced without your answer. A sentence that has the form and means something else can be saved; the reply shows the line, and "undo that" takes it back.
- **Where Claude Code keeps no record of the session,** the command cannot compare the note with what you wrote: after a "remember that ..." it lets any fact through until your next message. In Copilot on Windows it knows nothing of your messages and takes Claude's word for the yes.
- **What else that check does not see.** A third of a fact's telling words is enough for a match, so a rewording passes, also one that turns the meaning round. It compares the fact, not the file it goes to nor the command that is noted to check it. With `import`, that you chose from the list is Claude's word. A session is kept from writing the yes itself in the usual ways only; a less usual command could.
```

## dev/IMPROVEMENTS.md, row 27, last column

Until the sessions: `| working: 3 steps, checked by `dev/test_first_note.py`; loosens ask mode, so it waits for sessions |`
After them: `| **done** in VERSION (experiment NUMBER): 3 steps |`
