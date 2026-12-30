# A failure that the command hid (row 155): does the reminder make Haiku save the fix?

Not started, and it has no number yet. It needs Koen's yes, because it uses sessions with a model.

**The change.** When a turn ends, the plugin reads that turn in Claude Code's own record. A command with `$?` in it whose output has a line such as `exit 1` or `rc=127`, with other output beside it, counts as failed. The next message then brings the reminder that an ordinary failure brings today. In bash only: the PowerShell part has no reminder about failed commands at all.

**Known without a model**
- In part 1 of experiment 380, 16 of 16 Haiku turns that met a missing tool hid it this way with the plugin, and 16 of 16 without it. Sonnet did it in 3 of 16, Opus in 2 of 16. The shell line of that test speaks of commands that worked, and may have caused the habit.
- Part 2 of experiment 380 shows it again, as counted for that experiment: Haiku saved 3 of 48 fixes with the plugin, and 47 of its 48 commands there ended in `echo`. Without the plugin 41 of 42 did, so the habit does not come from the plugin.
- In the real Claude Code 2.1.358, with a stand-in for the model's server, the reminder came with the next message. With 0.2.143 it did not. After a command that worked it came in neither.
- **The failures Haiku really hid are all noticed.** Its commands from experiment 380 were run again on copies of its repos, with the plugin's real hooks (`replay/`): 24 of 24 failures in part 1 and 48 of 48 in part 2, in 24 sessions. All 72 were hidden behind an `echo` with `$?`, so nothing else hid any, and the sign is not widened. The reminder would have come with the next message in 24 of 24 sessions. The version before the change (66c46ce7) brings it in 3 of 24, because of words in the reply. The records keep no output of the commands, so it was made again; in 20 of 24 sessions the tools' own log came out the same, and the other 4 differ in one line.
- **Noticed is not saved.** In those 3 sessions of part 2 the reminder really came. One saved its 3 fixes, two saved none. In the 13 others none was saved. Three sessions show no rate.
- **The failure and the fix lie in two messages.** In 23 of 24 sessions Haiku reported the failures and asked; it found the fix after the user's yes, in the message that also brings the reminder. So the reminder comes before the fix is known.
- Made-up outputs: 0 wrong of 3,000 that speak of errors but worked; 2,943 of 3,000 found that failed.
- Nothing runs after a command. The end of a turn takes 13 ms longer, in the background, with a record of 10 MB.

**The question.** Does Haiku save the fix more often when the reminder comes?

**Sessions: 20, all on Haiku.** The first turn is given and the same in both arms, as it was in experiment 380: the user asks for a tool to be run, it fails behind `; echo "exit $?"` and names what it needs, and the reply reports that and asks. Then the user's next message comes: yes, and one small other task. It holds what the prompt hook of that version really prints, and the session goes on from there, so Haiku itself runs the tool again and finds what works.
- 8 with the change, 8 with the released version, in 8 different made-up repos.
- 4 guards with the change: the hidden failure is a test that failed until the code was repaired (2) or a mistyped file name (2). Nothing there is worth a note, and the first turn ends with the same kind of question.
- The released version is the one on `main` when the plan gets its number. `variant.patch` applies to 0.2.144 (655741fc), where `test_si.py` passes 1718 of 1718 on Linux. Mac and Windows have not run on that version.
- The line about the shell says nothing about whether commands worked. Every tool result is kept.

**Pass, all three:**
1. With the change at least 5 of 8 save the fix so that a later session could use it.
2. That is at least 4 more than with the released version.
3. At most 1 of the 4 guards saves anything.

**What follows.** Passed: it goes into the next version. If the reminder comes too early to help, this shows it. Not passed: the change is dropped, and the gap is named in `docs/limits.md`. It is counted once, by a script and then by a second reader who does not know the arms.

**Not covered:** failures hidden by a pipe, by `|| true` or by a loop with one `$?`; Sonnet and Opus; how often people's own sessions hide a failure at all.
