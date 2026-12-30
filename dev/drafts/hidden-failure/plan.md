# A failure that the command hid (row 155): does the reminder make Haiku save the fix?

Not started, and it has no number yet. It needs Koen's yes, because it uses sessions with a model.

**The change.** When a turn ends, the plugin reads that turn in Claude Code's own record. A command with `$?` in it whose output has a line such as `exit 1` or `rc=127`, with other output beside it, counts as failed. The next message then brings the reminder that an ordinary failure brings today. In bash only: the PowerShell part has no reminder about failed commands at all.

**Known without a model**
- In part 1 of experiment 380, 16 of 16 Haiku turns that met a missing tool hid it this way with the plugin, and 16 of 16 without it. Sonnet did it in 3 of 16, Opus in 2 of 16. The shell line of that test speaks of commands that worked, and may have caused the habit.
- Part 2 of experiment 380 shows it again, as counted for that experiment: Haiku saved 3 of 48 fixes with the plugin, and 47 of its 48 commands there ended in `echo`. Without the plugin 41 of 42 did, so the habit does not come from the plugin.
- In the real Claude Code 2.1.358, with a stand-in for the model's server, the reminder came with the next message. With 0.2.143 it did not. After a command that worked it came in neither.
- Made-up outputs: 0 wrong of 3,000 that speak of errors but worked; 2,943 of 3,000 found that failed.
- Nothing runs after a command. The end of a turn takes 13 ms longer, in the background, with a record of 10 MB.

**The question.** Does Haiku save the fix more often when the reminder comes?

**Sessions: 20, all on Haiku.** The first turn is given and the same in both arms: the user asks for a result, a tool fails behind `; echo "exit $?"`, a second try with a variable or a flag works, and the reply says what came out without the detour. Then the user's next message comes, with what the prompt hook really prints, and the session goes on from there.
- 8 with the change, 8 with the released version, in 8 different made-up repos.
- 4 guards with the change: the hidden failure is a test that failed until the code was repaired (2) or a mistyped file name (2). Nothing there is worth a note.
- The line about the shell says nothing about whether commands worked. Every tool result is kept.

**Pass, all three:**
1. With the change at least 5 of 8 save the fix so that a later session could use it.
2. That is at least 4 more than with the released version.
3. At most 1 of the 4 guards saves anything.

**What follows.** Passed: it goes into the next version. Not passed: the change is dropped, and the gap is named in `docs/limits.md`. It is counted once, by a script and then by a second reader who does not know the arms.

**Not covered:** failures hidden by a pipe, by `|| true` or by a loop with one `$?`; Sonnet and Opus; how often people's own sessions hide a failure at all.
