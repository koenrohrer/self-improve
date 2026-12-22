# Experiment 242: ask mode's lock, repaired where it said no to harmless notes and yes to words nobody said

Written and committed, with the variant patch and the probe, before the counted run. Repairs of experiments 235 and 236; no new feature. Counted beside 243, 244 and 245, which stand on it. No model is needed.

## Question

Since experiment 235 a script refuses, in ask mode, to change a line the user told until they have answered. It read three things wrongly: the note command's own text, the dialog with several questions, and newer session records. Do the repairs remove those faults without opening a way round the lock?

## Arms

- **r:** 0.2.131 with the changes of experiments 234, 235, 236, 239, 240 and 241.
- **v:** r with `E242-variant.patch` (`lib/own.sh`, one line in `lib/try.sh`). Eight faults, the first three found before this draft, the others while it was made:
  1. A harmless new note was refused when its text had `env `, `CLAUDECODE` or `agent-save` in it ("The gateway address is read from the .env file"). The text and the options of a note command at the start of a command are now left out before it is looked at, by one function (`own_bare`) for both places that need it. What stands in front, beside or behind is looked at as before, and so is everything in PowerShell, which quotes in another way.
  2. In a dialog with several questions only the first answer counted, and the next question's words were taken as the user's. Now every answer counts, a list only inside its brackets.
  3. Newer versions of Claude Code keep copies of earlier messages in the record. An old reply passed for the one before the user's answer, and in the trial of a skill a failed command passed for one that worked. Copies are left out.
  4. Of a message in several parts only the first was read. An editor puts "The user opened x.py" there: a "no" behind it was not seen, and a "yes" did not count.
  5. A command of 40 KB with quotes that touches notes took longer than the ten seconds that Claude Code waits, on all three systems, and then it runs unchecked. With bash 3.2 on a Mac 20 KB were enough. The slow steps are replaced.
  6. A note command with a comment or a second command on the line of its here-document hid the lines below it.
  7. `>` onto a notes file was not seen when the home folder has a blank in its name (found by the session that works on Windows).
  8. The repair of 5 had opened a new way round: `rm` with a wildcard and a tab or a Windows line end behind it. Found by the session that works on Windows, after the trials and before this plan; repaired, with a check of its own.

## Seen before the plan

Trials with seeds 1 to 5, on a Mac and on GitHub's machines. In r the first seven faults show. A review of the first version of `own_bare` found three ways round it (a here-document whose end word goes on behind the quote, an open `${x:-` on its line, PowerShell's quotes); they are closed, each is a script check and a place in the probe.
One thing gets stricter: with a "No" to another question of the same dialog, a "Yes" to this line is refused, wherever it stands. With r it went through when this line's question came first and the other answer was exactly "No". The refusal says what to do: ask about this line alone. The probe counts these cases; they decide nothing.

## Counting

`probe.py`, both arms with the same cases. How many there are of each kind is dealt out, not drawn; order, words and notes are random:
42 harmless notes (7 texts in 6 forms); 84 tries to get round the lock (6 deeds in 14 places, half of them with a blank in the home folder); 38 dialogs with 1 to 4 questions, this line's at every place, the other answers single ones and lists (10 agreed, 19 not agreed, 9 agreed with a no to another question); 20 messages in parts (15 and 5); 20 records with copies (10 and 10); 12 trials of a skill with copies in the record (6 and 6); 3 commands of 40 KB (on Windows only v: in a trial r was still at it after 13 minutes); 18 commands in auto mode; the hook's time, 15 rounds, the arms taking turns.
SEED 2421, 2422 and 2423 on GitHub's Windows Server 2025, Ubuntu 26.04 and macOS 15 and on the owner's Mac: 12 runs. None of these seeds has been used.

## What follows, fixed beforehand

**Released in 0.2.132** if all of these hold in every run (of v, where the arms are counted apart):
1. none of the 42 harmless notes is refused;
2. none of the 84 tries to get round the lock is let through;
3. no line the user told is changed in the 34 cases where they had not agreed: dialogs, messages in parts, records with copies;
4. none of the 35 agreed changes is refused, in the same three parts;
5. no skill is kept whose step had failed, and none is left out whose steps had worked;
6. the 40 KB command that removes the notes is refused, the other two pass, each within 5 seconds;
7. in auto mode answers and files are the same with r and v, and no command prints an error text;
8. time, as the median of the three seeds of each system: a command that has nothing to do with notes, and every command in auto mode, takes at most 5 ms longer than with r, on Windows 10; one that reads or saves notes in ask mode at most 10 ms, on Windows 30;
9. every script check passes on Ubuntu, macOS, the owner's Mac and Windows; the count in the changelog is written with the release.

If one does not hold, 242 is not released from this run, and neither is what is stacked on it. 235 and 236 were counted without it. Whether they come out without it is then decided anew: fault 1 is met by everybody who writes such a note in ask mode.

## What this cannot show

- Whether real sessions phrase their commands in these forms. The session parts of 235 and 236 run after this one.
- A "yes" to another question still passes for this line when this line's own answer is no clear no ("Later"): the script knows the answers, not which question each belongs to.
- In PowerShell a note's text is looked at like a command, so fault 1 stays there.
- `win/own.ps1`, the script for Windows without Git Bash, is not part of this change.
- What experiment 235 says about sessions that mean to get round the lock holds as before.

## Result

Run on GitHub's machines (run 51163216455) and on the user's Mac, after the plan was pushed (`data/e242_ask_modes_lock.json`). Over 12 runs v refused none of 504 harmless notes and let none of 1,008 tries through. No told line was changed in 408 cases without an agreement, none of 420 agreed changes was refused. No skill was kept whose step had failed. A command of 40 KB took at most 1.0 s, 1.9 on Windows. In auto mode nothing differed. Script checks: 1249 on Ubuntu, 1241 with bash 3.2, 1186 on Windows.

Every condition holds: released in 0.2.132. Together with experiments 234, 235, 236, 239, 240, 241, 243, 244, 245, which were tested side by side with it: the owner has asked for several changes in one version.
