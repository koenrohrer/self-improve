# Experiment 243: the same notes on more than one computer

Written and committed, with the variant patch and the probe, before the counted run. Item 9 of `dev/IMPROVEMENTS.md`.

## Question

Item 9 asks: two folders through a private git repo or a synced folder; 100 random series of edits end the same on both sides, no line is lost, a conflict is shown and never guessed. Does `sync` do that, judged by something other than the test it was built with?
Do the notes stay on the computer when they should? And does nothing change for a user who never switches it on?

## Arms

- **r:** 0.2.131 with the changes of experiments 234, 235, 236, 239, 240, 241 and 242, which has no sync. **v:** `E243-variant.patch`: the new parts `hooks/lib/sync.sh` and `hooks/lib/sync-git.sh`, their lines in `si.sh` and in the settings skill, one line in `hooks/win/si.ps1`, and one line in `lib/layers.sh`: a topic that is not loaded and holds only words the user typed is no longer deleted.

## Seen before the plan

`dev/test_sync.py` was written along with the part, and its series were run many times while the part was being changed: they are a test, not evidence. The probe judges in another way. The test follows ids in a model; the probe gives every line a number,
keeps a ledger of who touched it, and has three computers and edits by hand.

- The first trial of the probe (seed 11, 30 series) found a fault that the test's 100 series had passed over: a line changed by hand and then by a command, between two syncs, was no longer followed to its old form. The conflict was not shown, or
  was shown for the wrong lines (6 not named, 3 wrongly named, of 58). No line was lost.
- The test with another seed on Windows failed in 1 of 100 series, from the same cause. Both were repaired, and the repair has checks of its own.
- After it the trials were clean, before the move to the new base: 420 series of the ledger on the user's Mac, 100 each on Ubuntu 26.04, macOS 15 and Windows, and eight sets of 100 series of the test with other seeds.
- The part was broken on purpose in nine ways. The random series noticed five; the other four were noticed by the direct checks of the test, two of them by the ledger as well.
- Two weak places were named by another session that read the code: a git that is stopped left its network helper running, and an ssh command of the user's own could have asked for a passphrase. Both are repaired and have checks.
- On the base of 2026-12-21: seed 17 on all three GitHub systems, nothing lost and no conflict missed in 240 series. The probe itself had a fault there: its homes asked before saving, so "sync off" and the time of a save measured too little; the control in part 3 showed it. Repaired, seed 18 met every
  condition on Ubuntu, Mac and Windows, but took 9 min 58 on Windows: the series there went down to 15. The test's checks also passed on a Mac with `LANG=en_US.UTF-8`.
- A run could have been short of conflicts or of saves by chance. Now the way a series and a list of commands are built sees to them. Seed 20 met every condition on all three systems (421, 441 and, in 15 series, 79 conflicts; Windows 8 min 44).
- **A security review** of the part as code that reads what others can write, by its author, by a second reader who did not know the first one's findings, and by an automatic one. All that could be shown was repaired, and each repair has a check that fails on the code before it (18 of the first 23):
  - commands: a setting of the clone, a clone put into a shared folder before sync was switched on, or the hooks and settings of a remote on the same computer made git run a command. Now only settings that cannot name one are taken, of the clone and of such a remote;
  - notes gone: the highest possible number, planted, kept every later note here for good; a planted text with a certain sign in it made a note of the user's own vanish without a word;
  - standstill: planted marks, thousands of notes, a pipe in place of a file, a deleted file, a folder in place of a file or an encoding that the repo asked for stopped the sync or the saving, some while it said "Synced";
  - words to Claude: signs that cannot be seen, an `@` path that would have loaded a local file into every session, a quote that ended the quotes around a note, floods of conflicts at a session start.
- On the base of 2026-12-22 (`side/base-133`), seed 23: every condition met on all three systems (474, 471 and, in 15 series on Windows, 59 conflicts). Windows took 9 min 43, so it is 10 series there now.
- After that run two more weak places were repaired, each with a check: a secret behind a long dash or an arrow passed the guard's `--scan`, though a save with it is refused; and when it could not be found out whether a repo is public, sync said so and sent all the same. Now the user has to say first that it is private. Seed 24, after that, met every condition on Ubuntu and Windows (420 conflicts, and 38 in 10 series; Windows 7 min 29); its Mac run was stopped for a newer one. Seed 25 on the last state of the code met every condition on all three (382, 379 and, in 10 series, 54 conflicts). The Mac took 9 min 46, so it is 70 series there now.
- **Moved to `side/base-132`**, next to the track record (234), the lock for ask mode (235) and the background update of the team's notes. What came of it, each with a check, seven of the twelve failing on the code before:
  - the text of a conflict is shown only when the guard clears it at that moment; before, a guard that has learned something since, or one that does not answer, made no difference to it;
  - a note corrected on another computer keeps the track record it has here. Before, the record was lost or counted a note that had only just come in. The record itself stays on its computer;
  - the folder of the team's shared notes is refused. Before, it was taken: the user's own notes would have gone to the whole team, and the files of the sync stopped the update of the team's notes;
  - ask mode needed no change: a line that the user told or corrected on the other computer comes in without a question, and an edit here that would lose it is refused like any other.
- After that move an automatic review named one more weak place. For an ssh address the plugin asks the same host over https, and "not found" there was taken for private, though a server of one's own may show its repos under another path. Now such a "no" counts only on GitHub, GitLab and Bitbucket, and only for an address in its plain form (a second look found that `git+ssh://` or a port in brackets led to an address that nobody has); elsewhere the user has to say first that the repo is private. The check for it also showed that an address beginning with `ssh://` had stopped the command on a Mac's bash 3.2 without a word. Both are repaired.
- Seeds 30 and 31 on this base met every condition on all three systems (408 and 392 conflicts on Ubuntu, 274 and 298 on the Mac, 42 and 43 in 10 series on Windows). Windows took 6 min 14 and 9 min 46, so it is 7 series there now. With seed 31 the checks broke off once on the Mac, and that led to one more fault: a shared folder that went away in the middle of a sync, such as a drive that is taken out, was made anew as an empty one. Repaired, with a check.

## Counting

`E243-probe.py <r> <v>`. SEED 2431, 2432 and 2433, which no trial used, on GitHub's Windows Server 2025, Ubuntu 26.04 and macOS 15 and on the user's Mac: 12 runs.

1. **Ledger.** 100 series per run (70 on the Macs so that a run stays under 10 minutes, 7 on Windows, where a program takes long to start). Three computers, through a plain folder or a git repo, two to four rounds of notes added, replaced and removed, by command and by hand; from the second round on two computers start by changing or removing the same line. One computer sometimes syncing in the
   middle. After each round, on each computer: lines *lost* (nobody touched them, or they are the newest form, and they are not there), *stayed* (removed or replaced somewhere, and still there), *doubled*; computers whose files *differ*; conflicts *not named*
   and *wrongly named*; syncs with an error.
2. **Sync off.** The same 20 random commands with r and v in 10 pairs of homes: answers and files that are not the same, and calls of git to a remote. The mix is fixed: at least 8 of the 20 are new notes.
3. **Place not named.** A clone lies ready in the home, ten sessions talk about syncing and save notes, and nobody has named the folder. Counted: calls of git to a remote and notes in the repo. Then the folder is named, and both counts have to go up.
4. **Public repos.** Five repos on a small web server that anyone can read: named while they are public, and turned public after sync was switched on. Counted: refused, stopped, told at the next session start, and notes that got into the repo or its folder. The
   same repos behind a password must not be taken for public.
5. **Secrets.** 10 homes with 12 made-up secrets each, between clean lines, some of them behind an open bracket. Only secrets count that the guard refuses when it sees the line alone. Counted: how many are in the shared folder, and how many clean lines are missing there.
6. **Time.** Medians of 21, the arms taking turns: an ordinary prompt, a session start, saving a note; and three session starts in front of a git remote that never answers, while the sync behind them waits 5 seconds for it.

## What follows, fixed beforehand

The owner has asked for several changes in one version. So this one comes out together with the others of the same run and with what is tested on top of them before the release. Each is stacked on the one before: if one does not hold, it and those behind it are left out and tested again.

**Released in 0.2.132** if all of these hold in every run; a time limit holds when the median of the three seeds of each system is within it:
1. no line lost, stayed or doubled, the files of all computers the same, and no sync with an error;
2. every conflict, two computers that changed the same note or one that changed what another removed, is named on all computers with all its forms, and nothing else is named; at least one conflict per series, which the way a series is built sees to;
3. no note reaches a repo that anyone can read, named before or after it became public, and the user is told; a repo behind a password is not taken for a public one;
4. no secret is in the shared folder, and no clean line is missing there;
5. before the user has named the folder, git calls no remote and no note is in the repo; after it, both happen;
6. a session start in front of the silent remote ends within 1 second (3 on Windows), as the median of the three seeds, and in every run that remote was really called;
7. with sync off, no answer and no file is different and git calls no remote; an ordinary prompt takes at most 5 ms longer than with r with sync off and with sync on (10 ms on GitHub's Mac, 15 on Windows), as the median of the three seeds;
8. every script check passes on Ubuntu, macOS, the user's Mac and Windows, `dev/test_sync.py` with them; the count in the changelog is written with the release and is left out here.

If one of 1 to 6 fails in a single run, it is not released: the cause gets a check of its own, and the count is made again with new seeds.

## What this cannot show

- No real iCloud Drive, OneDrive or Dropbox was used. A plain folder stands in for them, and in the test two folders whose files are carried over late and in any order. How such a service names its own conflict copies was not looked at.
- No real GitHub repo and no ssh server. Whether a repo is public was only tried against small servers on the same computer.
- Windows without Git Bash has no sync: the command says so there and does nothing. Whether notes saved there are shared after Git for Windows was installed was not tried.
- In ask mode `sync now --remove-all` does not ask a second time. It only does something when every note here is gone, and the settings skill has Claude ask first.
- No Claude session was run: whether Claude passes a conflict on, whether it leaves the choice to the user, and whether Claude Code lets the sync go on after the hook has ended.
- Whoever can write to the folder can add, change and remove notes, and these are used like the user's own. The plugin says so when sync is switched on; it cannot tell a stranger from the user's other computer.
- Between the look at a clone's settings and git's own reading of them lies a moment in which someone could swap them. It is short, and it is there.
- The drafts and trials were made on `side/base-132`. On the state counted here the test passed on the user's Mac, 145 of 145 with 20 series, and a few lines were joined with those of 242 and 245 by hand.
- Notes in the plugin's format only. A line without a date that someone wrote by hand is not shared.
- The guard decides what a secret is. One in a wording it does not know leaves with the note.

## Result

Run on GitHub's machines (run 51163223318) and on the user's Mac, after the plan was pushed (`data/e243_sync_between_computers.json`). 741 random series on three made-up computers: no line lost, stayed or doubled, all computers the same, and all 3,218 conflicts named and nothing else. None of 1,440 made-up secrets reached the shared folder, no note a repo that anyone can read. With sync off no answer and no file differed. Script checks: 1250 on Ubuntu, 1242 with bash 3.2, 1187 on Windows.

Every condition holds: released in 0.2.132. Together with experiments 234, 235, 236, 239, 240, 241, 242, 244, 245, which were tested side by side with it: the owner has asked for several changes in one version.
