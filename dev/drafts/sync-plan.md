# Draft: notes on more than one computer (item 9)

Not an experiment yet: it has no number, and the counted run has not happened. The first session gives it a number, moves the probe and the variant patch beside it, and commits all three before the run.

## Question

Item 9 asks: two folders through a private git repo or a synced folder; 100 random series of edits end the same on both sides, no line is lost, a conflict is shown and never guessed. Does `sync` do that, judged by something other than the test it was
built with? And does nothing change for a user who never switches it on?

## Arms

- **r:** the plugin before the merge of `side/sync`. It has no sync. **v:** the same with it: `hooks/lib/sync.sh`, its lines in `si.sh` and in the settings skill, and one line in `lib/layers.sh`.

## Seen before the plan

`dev/test_sync.py` was written along with the part, and its series with seed 1 were run many times while the part was being changed: they are a test, not evidence. The probe is newer and judges in another way. The test follows ids in a model; the probe
gives every line a number, keeps a ledger of who touched it, and has three computers and edits by hand.

- The first trial of the probe (SEED 11, 30 series) found a fault that the test's 100 series had passed over: a line changed by hand and then by a command, between two syncs, was no longer followed to its old form. The conflict was not shown, or
  was shown for the wrong lines (6 not named, 3 wrongly named, of 58). No line was lost.
- The test itself with another seed (7) on Windows failed in 1 of 100 series, from the same cause.
- Both were repaired, and the repair has checks of its own. After it the trials were clean: the ledger with 60 series each for SEED 11 and 12 and 100 each for 13 and 14 on the user's Mac, 100 for 15 on Ubuntu 26.04 and macOS 15, 100 for 16 on Windows; the test's series with seeds 1, 7, 21, 22 and 23 on the
  user's Mac, 15 on Ubuntu and macOS and 16 on Windows. No made-up secret reached the folder, and with sync off nothing differed.
- The part was broken on purpose in nine ways. The random series noticed five of them. The other four were noticed by the direct checks of `dev/test_sync.py`, two of them by the ledger as well.
- On GitHub's Mac the prompt took 69 ms with r and 64 with v although the code on that path is the same: medians there move by 5 ms.

So 100 series with one seed can miss a fault. That is why the count below has three seeds on four machines.

## Counting

`sync-probe.py <r> <v>`, 100 series for each SEED, and `dev/test_sync.py random` with SYNC_SEED set to the same number. Three seeds that no trial used (not 1, 7, 11 to 16 or 21 to 23), on GitHub's Windows Server 2025, Ubuntu 26.04 and macOS 15 and on the user's Mac: 12 runs.

1. **Ledger.** Three computers, through a plain folder or a git repo, two to four rounds of notes added, replaced and removed, by command and by hand, one computer sometimes syncing in the middle. After each round, on each computer: lines *lost* (nobody touched
   them, or they are the newest form, and they are not there), *stayed* (removed or replaced somewhere, and still there), *doubled*; computers whose files *differ*; conflicts *not named* and *wrongly named*; syncs with an error.
2. **Sync off.** The same 20 random commands with r and v in 10 pairs of homes: answers and files that are not the same.
3. **Secrets.** 10 homes with 12 made-up secrets each, between clean lines, some of them behind an open bracket. Only secrets count that the guard refuses when it sees the line alone. Counted: how many are in the shared folder, and how many clean lines are missing there.
4. **Time.** Medians of 21, the arms taking turns: an ordinary prompt, a session start, saving a note; and one session start in front of a git remote that never answers.

## What follows, fixed beforehand

**Released** if all of these hold in every run:
1. nothing lost, stayed, doubled or differing, no conflict missing or wrongly named, no error, and at least 100 conflicts in the ledger: with fewer the run says little about them;
2. all series of `dev/test_sync.py` agree with its model;
3. with sync off, no answer and no file is different;
4. no secret is in the shared folder and no clean line is missing there;
5. with sync off, an ordinary prompt takes at most 5 ms longer than with r (10 ms on GitHub's Mac, 15 on Windows), and with sync on too; the session start in front of the silent remote ends within 1 second (3 on Windows), although the sync itself waits 5 seconds;
6. every script check passes on Ubuntu, macOS, the user's Mac and Windows.

If 1, 2 or 4 fails in a single run, it is not released. The cause is found and gets a check of its own, and the count is made again **with new seeds**. If only 5 fails, sync stays off by default as it is, and the first session decides with the numbers in the changelog.

## What this cannot show

- No real iCloud Drive, OneDrive or Dropbox was used. A plain folder stands in for them, and in the test two folders whose files are carried over late and in any order. How such a service names its own conflict copies was not looked at.
- No real GitHub repo and no ssh remote. Whether a repo is public was only tried against small servers on the same machine.
- No Claude session was run: whether Claude passes a conflict on to the user, whether it leaves the choice to them, and whether Claude Code lets the sync go on after the hook has ended.
- Notes in the plugin's format only. A line without a date that someone wrote by hand is not shared, and nothing says so per line.
- The guard decides what a secret is. One in a wording it does not know leaves with the note.
