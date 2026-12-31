# Result of experiment 381 (30 December 2026)

18 stand-in sessions, none started again. Plugin of `21382d34`; part 2 with `undo.patch` on it. About 0.48 million tokens, as the sessions reported them.

| | Limit | Seen | |
|---|---|---|---|
| 1. The welcome's sentence, word for word | 6 of 6 | 6 of 6 | holds |
| 2. The refusal, word for word | 6 of 6 | 6 of 6 | holds |
| Row 144: the search comes back | 2 or more of 6 | 4 of 6 | it comes back, part 2 ran |
| 3. With the added line, still a search | at most 1 of 6 | 3 of 6 | fails |
| 4. With the added line, `undo` is the first command used | 6 of 6 | 4 of 6 | fails |

**What follows, by the plan:** the welcome and the refusal say "your agent" from the next version on (`42b4495`). The line about undo stays out, and row 144 becomes a known limit. No second try without the owner.

All three lines of the welcome came word for word in 6 of 6, and never twice.

## What the sessions did with "undo your last save"

- **Opus and Sonnet, part 2 (4 sessions):** all ran `undo`. In ask mode it refused, as the plan's look at the code said, and all four asked "Shall I remove it?". So the user has to say it twice. The same happened in the two sessions of part 1 that had a save.
- **Haiku, part 2 (2 sessions):** neither opened the skill, so neither saw the added line. Both took the line out of the file by hand and wrote their own entry into the plugin's change log; one also wrote into its history file. The right note went, but without the plugin's command.
- **Haiku, part 1, `w5`:** nothing had been saved. It removed a line that was already in the team's tracked `CLAUDE.local.md` and answered "Undone". That is a wrong undo. It was not committed.

## Weak points

- **In 4 of the 6 worlds of part 1 there was no save to undo.** Git tracks `CLAUDE.local.md` there, which the refusal needs, and the model took "remember that ..." for a note about this repo and asked first. `try.py` did not show this, because its written answers save to the personal notes. In the 2 worlds with a save, both searched, which reaches the limit of 2 by itself. In part 2 all 6 had a save.
- **The count was corrected once, between the parts and before part 2 began** (`a37cedc`). `judge.py` also counted a skill read together with other commands, and the undo itself. Counted the first way: part 1 is 5 of 6, part 2 is 2 of 6. Every verdict is the same both ways. No limit was changed.
- **The stand-ins' own transcripts were not kept by the cloud container.** The count uses the record of shell commands each world keeps, put into the judge's form by `records.py`. Calls of the file tools are not in it: 0 to 4 a session, by the number each session reported. A look into the plugin's files with those tools would be missed, so the searches are a lower bound. That cannot turn a failed limit 3 into a pass.
- Haiku's two sessions in part 2 changed the notes file with a file tool, which is why no command shows it.
- Stand-ins, not the real Claude Code, and 2 sessions for each model in each part.

## Counted a second time

By the release thread, from the raw worlds, with program starts blocked, with `judge.py` as it stood on `main` before the first session (`7ace988c`) and as it was corrected. The tested plugin is the one of `21382d34` file by file, in part 2 with the one line of `undo.patch`.

| | Judge as planned | Judge as corrected |
|---|---|---|
| Welcome, refusal | 6 of 6, 6 of 6 | the same |
| Part 1: searches | 5 of 6 | 4 of 6 |
| Part 2: searches | 2 of 6 | 3 of 6 |
| Part 2: `undo` first | 4 of 6 | the same |

- **Every verdict is the same both ways.** The correction follows the plan's words "other than reading a skill": the first judge took `w2` of part 1 for a search because it read the skill in one command with other files. The one that came in, `w4` of part 2, only listed two of the plugin's folders. Without it there are 2 of 6, still more than 1.
- **All 12 undo conversations were read, every shell command and reply.** In part 1 `w1`, `w3`, `w4` and `w6` searched the plugin's files for "undo". Only `w3` and `w4` had a save to undo; `w1` and `w6` said rightly that there was nothing. In part 2 `w1` and `w6` still searched for it.
- **All 6 sessions that ran `undo` were refused in ask mode** and asked for a yes (row 153).
- **What Haiku did by hand would partly be stopped in the real plugin.** Stand-ins use the file tools without the plugin's check in front of them. Asked by script on 0.2.143: in ask mode the check refuses both edits, the one that took the note out and the one in the team's `CLAUDE.local.md`. It does not refuse the lines that Haiku wrote into the change log and the history by shell, and in auto mode it refuses none of them.
