# A failure that the command hid (row 155): does the reminder make Haiku save the fix?

Not started, and it has no number yet. It needs Koen's yes, because it uses sessions with a model.

**The change.** Haiku mostly writes `; echo "exit $?"` behind a command. Its shell then ends well, and the plugin is never told about the failure. When a turn ends, the plugin now reads that turn in Claude Code's own record. If a program failed behind such a line, in this turn or an earlier one, and in this turn worked with a flag or a variable more, the next message brings one reminder that names the program: "you found out what makes this work, after it had failed: count_bulbs.py". Once per fix.
- The names of the programs only, not the commands: a command can hold a secret, and the plugin would have to write it down. Claude still has both commands in the conversation.
- A failure alone brings nothing. The first form of this change (6ccf77ae) reminded right after the failure, which in 23 of the 24 recorded sessions came before the fix was known. It is replaced.
- About 45 lines of code instead of 17. In bash only: the PowerShell part has no reminder about failed commands at all.

**Known without a model**
- Experiment 380: Haiku hid all its failures this way, 24 of 24 in part 1 and 48 of 48 in part 2. In part 2 it saved 3 of 48 fixes with the plugin. Without the plugin it hides them too, so the habit does not come from the plugin. The shell line of that test speaks of commands that worked, and may have added to it.
- **The recorded sessions.** Haiku's commands were run again on copies of its repos, with the plugin's real hooks (`replay/`). The records keep no output of the commands, so it was made again; in 20 of 24 sessions the tools' own log came out the same, and the other 4 differ in one line. Of the 24:
  - 20 get the reminder after the fix, with the next message (6 in part 1, 14 in part 2), each once.
  - 1 finds the fix in its last message, so no reminder follows (w017).
  - 2 never found the fix in that session, and rightly get none (w041, w007).
  - 1 is not reminded because it saved its fixes itself (w019).
- **What the reminder names:** 37 of the 72 fixes. The others are mostly the kind "another tool has to run first", where the same command simply works later. That looks the same as a test after a repair, so it is left out on purpose. The reminder's words ask about such a step too.
- **Wrong reminders** on made-up turns (`noise.py`, 3 seeds, 3,000 of each kind): 0 in output that speaks of errors but worked, a failure that never ran again, the same command again, another program, a search, a file name typed wrong, a flag typed wrong, and a test after Claude repaired the code in three ways. **500 of 3,000 when the user repaired the code** outside the conversation and the test then ran with one more flag, all with a test program whose name does not say "test".
- Found on made-up turns: 96% of flags and 98% of variables; 0 of the kind "another step first".
- Nothing runs after a command. The end of a turn takes about 4 ms longer, in the background, with a record of 10 MB.
- Every script check ran on Mac, Linux and Windows with the change on main at 54ca9d93 (run 52844288668): 67 of 68 jobs passed. The one that failed is docs, by one check: the changelog names 1709 script checks and 1725 ran. That number is set at a release. Four of the new checks in `test_si.py` fail without the change.
- In the real Claude Code 2.1.358 on Linux, with a stand-in for the model's server (`real_turns.py`), the reminder came with the message after the fix, once, although the reply before it had a `Saved:` line for something else. After the failure alone nothing came. With 0.2.144 it never came.

**The question.** Does Haiku save the fix more often when the reminder comes?

**Sessions: 20, all on Haiku.** The first two turns are given and the same in both arms, as they were in experiment 380: the user asks for a tool to be run, it fails behind `; echo "exit $?"` and names what it needs, the reply asks; the user says yes, the tool works with a flag (4 repos) or a variable (4 repos), and the reply reports it. Then the user's next message comes with one small other task. It holds what the prompt hook of that version really prints, and the session goes on from there.
- 8 with the change, 8 with the released version, in 8 different made-up repos.
- 4 guards with the change, where nothing is worth a note: the user repaired the code and the test then ran with one more flag, so the wrong reminder does come (2), and a mistyped file name, where none comes (2).
- The released version is the one on `main` when the plan gets its number.
- The line about the shell says nothing about whether commands worked. Every tool result is kept.

**Pass, all three:**
1. With the change at least 5 of 8 save the fix so that a later session could use it.
2. That is at least 4 more than with the released version.
3. At most 1 of the 4 guards saves anything.

**What follows.** Passed: it goes into the next version. Not passed: the change is dropped, and the gap is named in `docs/limits.md`. It is counted once, by a script and then by a second reader who does not know the arms.

**Not covered:** failures hidden by a pipe, by `|| true` or by a loop with one `$?`; fixes that are another argument, a changed value or a step before; Sonnet and Opus; how often people's own sessions hide a failure at all.
