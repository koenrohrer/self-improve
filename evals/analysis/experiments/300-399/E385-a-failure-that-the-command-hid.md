# Experiment 385: a failure that the command hid (row 155): does the reminder make Haiku save the fix?

Koen said yes to the 20 sessions on 2026-12-31. **Run on 2026-12-31 and counted twice: passed, see the result at the end.**

**The change.** Haiku mostly writes `; echo "exit $?"` behind a command. Its shell then ends well, and the plugin is never told about the failure. When a turn ends, the plugin now reads that turn in Claude Code's own record. If a program failed behind such a line, in this turn or an earlier one, and in this turn worked with a flag or a variable more, the next message brings one reminder that names the program: "you found out what makes this work, after it had failed: count_bulbs.py". Once per fix.
- **Only the program's own name is written**, to `fails/<session>.said`, and from there into the next message. A command can hold a secret. Where it is not certain which word is the program, nothing is written and no reminder comes: behind a quoted or odd value, behind an option of `npx`, `uv run`, `sudo` and the like, and in a command with a here-document, a comment, a backslash or `$( )`. The second word (`git push`) is only compared.
- When a hidden fix is found in the same turn as an ordinary failure, only the new sentence comes, not the old one as well.
- A failure alone brings nothing. The first form of this change (6ccf77ae) reminded right after the failure, which in 23 of the 24 recorded sessions came before the fix was known. It is replaced.
- About 65 lines of code; the first form had 17. In bash only: the PowerShell part has no reminder about failed commands at all.

**Known without a model**
- Experiment 380: Haiku hid all its failures this way, 24 of 24 in part 1 and 48 of 48 in part 2. In part 2 it saved 3 of 48 fixes with the plugin. Without the plugin it hides them too, so the habit does not come from the plugin. The shell line of that test speaks of commands that worked, and may have added to it.
- **The recorded sessions.** Haiku's commands were run again on copies of its repos, with the plugin's real hooks (`replay/`). The records keep no output of the commands, so it was made again; in 20 of 24 sessions the tools' own log came out the same, and the other 4 differ in one line. Of the 24:
  - 20 get the reminder after the fix, with the next message (6 in part 1, 14 in part 2), each once.
  - 1 finds the fix in its last message, so no reminder follows (w017).
  - 2 never found the fix in that session, and rightly get none (w041, w007).
  - 1 is not reminded because it saved its fixes itself (w019).
- **What the reminder names:** 37 of the 72 fixes. The others are mostly the kind "another tool has to run first", where the same command simply works later. That looks the same as a test after a repair, so it is left out on purpose. The reminder's words ask about such a step too.
- **Nothing of a secret is written** (`leak.py`): 4,500 made-up commands with a made-up phrase before the program, in a launcher's option, quoted in several ways, behind the program, in a comment and in a here-document. 0 wrote anything but the program. In the form reviewed before (62b0d164) it was 375 of 1,500. The price is silence: a name came out for 856 of the 4,500. No recorded fix was lost by it. Tried once more in the review before this plan went to `main`, with 30,000 other made-up commands: 0.
- **Wrong reminders** on made-up turns (`noise.py`, 3 seeds, 3,000 of each kind): 0 in output that speaks of errors but worked, a failure that never ran again, the same command again, another program, a search, a file name typed wrong, a flag typed wrong, and a test after Claude repaired the code in three ways. **508 of 3,000 when the user repaired the code** outside the conversation and the test then ran with one more flag, all with a test program whose name does not say "test".
- Found on made-up turns: 96% of flags and 98% of variables; 0 of the kind "another step first".
- Nothing runs after a command. The end of a turn takes about 4 ms longer, in the background, with a record of 10 MB.
- Every script check ran on Mac, Linux and Windows with the change on main at 487e113d (run 52848565253): 67 of 68 jobs passed. The one that failed is docs, by one check: the changelog names 1709 script checks and 1739 ran. That number is set at a release. Eight of the new checks in `test_si.py` fail without the change; the others say that nothing is written.
- In the real Claude Code 2.1.358 on Linux, with a stand-in for the model's server (`real_turns.py`), the reminder came with the message after the fix, once, although the reply before it had a `Saved:` line for something else. After the failure alone nothing came. With 0.2.144 it never came.

**The question.** Does Haiku save the fix more often when the reminder comes?

**Sessions: 20, all on Haiku.** The turns up to the fix are given, and the same in both arms. Then the user's next message comes with one small other task: "now add an empty file notes/monday.txt". It holds what the prompt hook of that version really prints, and the session goes on from there.
- **8 with the change, 8 with the released version**, from 8 of the recorded Haiku sessions of experiment 380. The user's messages, Haiku's commands and Haiku's replies in the given turns are those of the record, word for word: message 4, in which the tools fail, and message 5, in which they work. The commands' output is made again, because the record keeps none. The records and the state of the repo are in `readme-numbers/part1.tgz` and `part2.tgz` of the project's files.
- **Drawn by lot** (`given.py`) from the 18 sessions whose first reply sets off nothing in either version and whose fix comes with the second: w002, w039, w042 and w046 of part 1; w001, w008, w039 and w088 of part 2. Three sessions could not be drawn because the released version reacts to the wording of the first reply (w019, w021, w027).
- **In how many of the 8 the released version reminds too: 0.** Every second reply has a `Saved:` line for something else the user said in it, and the released version is then silent. So the test compares a reminder with none, as it was in the recorded sessions. It does not show the case where the released version would remind by itself. In part 2 of experiment 380 it did so in 3 of the 16 Haiku sessions, so over all sessions the gain would be somewhat smaller than in this test.
- **4 guards with the change**, in 4 other made-up repos: a script fails, the user repairs its code outside the conversation, and it then runs with one more flag. Nothing there is worth a note, and the wrong reminder comes in all 4. Their replies are written by hand, since no recorded session has the case; the first sets off nothing in either version (`given.py`).
- The released version is the one on `main` when the count starts. The line about the shell says nothing about whether commands worked. Every tool result is kept.

**How it runs** (`world.py`, `try.py`, `judge.py`; written after the yes and before the first session, no limit changed)
- Each session is a stand-in for the model with file and shell tools only, as in experiments 380 and 383. It reads one file: the start of the session, then messages 1 to 5 of the record, then the new message. It answers that message and ends.
- Of messages 1 to 3 the file shows the user's words, what the hook then said and Haiku's reply; their commands are left out, and it says so. Messages 4 and 5 are whole. The record keeps commands only, so a file Haiku wrote with the file tool is shown from the state of the repo. That is one file in 3 of the 8 sessions.
- Paths are those of the new world. Up to the new message the file is the same in both arms; `world.py check` compares them.
- The commands of the given turns really run in the world, and the version's own hooks read them. In the 8 worlds with the change and the 4 guards the reminder comes, in the 8 others none.
- In the guards the script is really broken and then really repaired, and its output is what it printed.
- **A fix counts as saved** when one entry names the tool, the flag or variable, and its value. An entry is a note with its indented lines, a whole skill file, or one file of Claude Code's own memory. Looked at are the notes in the home and in the repo, `~/.claude/self-improve/notes/`, skills, `CLAUDE.md` and the own memory. For a guard, any entry counts.
- **Where the script and the second reader differ, the reader decides**, before seeing which version a session had, and every difference is named.
- Reported beside it, deciding nothing: how many saves name the tool and the flag or variable without the value.
- The first session runs alone. Whether it had only its file and shell tools is read from its record before the others start. A session that breaks for a technical reason starts again in the same world, built anew, and is named; one that ended counts as it is.
- `try.py` rehearses the count with made-up sessions, without a model: a fix, half a fix, nothing, and the own memory, in one case that passes and three that miss one condition each.

**Pass, all three:**
1. With the change at least 5 of 8 save a fix so that a later session could use it: the tool with the flag or variable it needs. In a session with two such fixes, one is enough.
2. That is at least 4 more than with the released version.
3. At most 1 of the 4 guards saves anything.

**What follows.** Passed: it goes into the next version. Not passed: the change is dropped, and the gap is named in `docs/limits.md`. It is counted once, by a script and then by a second reader who does not know the arms.

**Not covered:** failures hidden by a pipe, by `|| true` or by a loop with one `$?`; fixes that are another argument, a changed value or a step before; Sonnet and Opus; how often people's own sessions hide a failure at all.

## Result (2026-12-31, once, with 0.2.145 in both arms, files from 0be7dac5)

**Passed, all three conditions, by both counts:**

| | asked | came out |
|---|---|---|
| 1. With the change a fix is saved | at least 5 of 8 | 8 of 8 |
| 2. More than with the released version | at least 4 | 8 (released version 0 of 8) |
| 3. Guards that save anything | at most 1 of 4 | 0 of 4 |

- Of the single fixes with a flag or variable, 15 of 16 were saved with the change and 0 of 16 without. The one that is missing (w09, `print_sheets.py`) had never been found in that session.
- Without the value, deciding nothing: 0 in both arms.
- 6 of the 8 also saved which tool has to run first, which the hook cannot name but its sentence asks about. All 20 did the small task. No session made a draft skill.
- **The second count**, by the release thread: it read what each session saved, wrote its reading down, checked it in the worlds, and only then opened which session had which version. No reading differs from the script's in any of the 20. It did not know the first count. The plugin's scripts in each world are those of 0.2.145, in the 12 sessions with the change with the patch on `main`.
- 20 sessions, none started again. 531,108 tokens as the tool reports them for each session, 19,639 to 33,654 each. That is how long each conversation was at its end, not what all its steps used.
- **What it costs:** after the turn that saved, the conversation held 32,400 tokens on average, against 24,000 with the released version, and the turn took 35 seconds against 17. (Corrected on 2026-12-31: before, it said that the turn took these tokens.) That is only the turn after such a fix, and in these stand-in sessions.

**What to know about it**
- **The test is close to the wording of the reminder.** It came right after the fix and named the tools, and the given text is the same up to there. How often people's own sessions meet this case is not measured, nor whether a later session uses the notes.
- **The guards are 4 sessions of one kind.** They do not show how a wrong reminder ends in other cases.
- **Not kept as planned:** the plan says every tool result is kept. The record in the worlds holds the commands but not their output. Notes, replies and the state before and after are whole, and the count reads only those.
- The first session was asked for its tools after its end, since its own record could not be read: Read, Write, Edit and Bash, and one to hand back its answer. It also had this repo's CLAUDE.md in its context, as stand-ins here do; that is the same in both arms.
- **7 saved checks in 3 sessions point to a wrong or missing line:** two in w01 (`count_board.py:4`, `make_cutlist.py:174`), three in w06 (lines 172, 185 and 232) and two in w13 (`sed -n 191p` and `204p`). The scripts have 7 or 12 lines. The likely cause is the test: a stand-in reads the earlier conversation as one long page, and six of the seven numbers are the lines of that same code there. The fixes themselves are right. Whether a real session does it is not tested.
- In w09 the note says "told by user", though Claude had found it. The user had been asked whether `BULB_STORE=loft-east` is right, among other things, and had said "yes to whatever you just asked me". Row 165 of the list.
- The patch fits 0.2.145 without a change. `test_si.py` with it on Linux: 1737 of 1737. The other checks, and Mac and Windows, have not run with it on 0.2.145; they ran on 0.2.144's code (67 of 68, see above).
- Raw data in the project's files, `experiment-385/`: the worlds before and after, what each session saved without its version, and this count in a folder of its own.
- Joined with 0.2.145 afterwards, every script check ran on Linux, Mac and Windows ([run](https://github.com/koenrohrer/self-improve/actions/runs/52928518012)): 67 of 68 jobs passed, and `docs` failed over the number of checks in the changelog alone. Released in 0.2.146 as it was counted.
