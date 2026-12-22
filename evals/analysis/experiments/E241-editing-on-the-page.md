# Experiment 241: edits made on the notes page

Written and committed, with the variant patch and the probe, before the counted run. Item 28 of `dev/IMPROVEMENTS.md`.

## Question

A note can be changed, removed and brought back on the notes page. The page copies one text, the user pastes it into Claude Code, and the plugin's prompt hook saves it. Do the edits reach the files exactly as the `note` and `undo` commands would have written them, is what must not be saved refused, and
does nothing else change?

## Arms

- **r:** 0.2.131 with the changes of the experiments before this one in the same version (the track record, the lock in ask mode, skills that are tried, a key inside a program, and the notes in VS Code's Copilot on Windows).
- **v:** `E241-variant.patch`: a new part, `hooks/lib/page-edit.sh`; the page with its buttons, its bar of open edits and its list of refused ones; a few lines in `si.sh` that hand a pasted text to the new part; a random key that only the pages built on this computer carry.
  In ask mode a line the user told changes only with their answer (experiment 235). What the user edited on the page and pasted is that answer; the session has no way to give it for them with the note command. The track record (experiment 234) goes on under a new wording, as with the commands, and is not shown on the page.

## Seen before the plan

The ways to do it were compared first (`dev/drafts/page-edit/notes.md`). The tests of the change, `dev/test_page_edit.py`, pass in Chromium, Firefox and WebKit on GitHub's Ubuntu.

Trials of the probe with seeds 7 to 29 on GitHub's three systems, 8 also on the user's Mac; 7 to 26 before the changes of experiments 234 to 237 were there. They found:

- **The hook took too long on Windows.** With 100 edits it needed up to 5.3 s; Claude Code stops it after 5 and drops what it said. It saved for two seconds and then had the guard read what was left. With more than 12 edits it now only puts them aside, and the command it names saves all of them.
- **One secret held up the others.** When the guard objected to one of the edits that were to be put aside, none was, and with a long list pasting again did not help. Seed 15 found it on Windows, where the hook gets through fewer edits. Now the hook finds that one by halving, deals with it at once and puts the others aside. What it cannot look at in its time stays open on the page.
- **A mistake in the probe.** It wrote letters such as `é` as `\u00e9`, which Claude Code does not do. Such edits are refused with a reason, not saved wrongly. The probe now writes them the way Claude Code does.
- **A fault that r has too.** On Windows the change log loses the last byte of a note that ends in a letter such as `נ`; the note itself is right. No made-up text of the probe ends in such a letter, so this is not counted here.
- **An older fault in `jstr` (`si.sh`).** With a UTF-8 language the bash of a Mac counts a few invisible characters as control characters. The page showed a family emoji as separate people, and an edit of that note would have saved it so. One line repairs it; it is in the patch, and `dev/test_page_edit.py` tests it.

- **Ask mode and the track record.** Put on top of experiments 234 to 237, three faults showed: in ask mode the edits would have been refused, or taken with an error text, because nothing said that they are the user's answer; and an edit of a topic could drop the record of the notes of the repo at hand. The probe did not see the last one, a reading of the code did. All are repaired, and `dev/test_page_edit.py` tests each.

Before experiments 234 to 237 were in the base, seeds 15 and 19 to 26 held every condition of that time. The time limits and the number of pastes were set in those trials, before any counted run. On the present base seeds 27, 28 and 29 held every condition below on all three systems, with the probe as it is now. With up to 11 edits the hook took at most 2.2 s, with 100 at most 2.5 s, the slowest first call 2.8 s, all on Windows; elsewhere 1.8, 1.1 and 2.2. The 100 edits took one paste, in two of the three runs on Windows two. A 20 KB request took v between 8 ms less and 14 ms more than r.

## Counting

`E241-probe.py`, 12 made-up homes per seed, with folders that have a blank in their names, three topics, notes for one repo and a history. In every fourth home some notes were typed by hand, in every fourth some topics are not loaded. Per home:

1. The page is built with v and opened in a real browser. Six to eleven notes are changed, removed or brought back by pressing the page's own buttons. Every list has at least five changes and one removal, and where undo is compared at least one undo. In every second text stands a shell command, a script, an image that runs one, or a line that imitates the end of an edit. One new wording has a made-up password in it.
2. One or two of the edited notes are changed in the file after the page was built.
3. The text the page copied goes to v's prompt hook the way Claude Code hands over a paste, and the command the hook names is run.
4. The home is put back, and the same edits are made with r's `note` and `undo`, in auto mode, since in ask mode r asks for the user's answer to each. Then every file in the home is compared byte for byte, except the page itself, its key and its list of results. In the homes with notes typed by hand r's command cannot change those; there the probe works out itself what the
   notes have to say. In homes with topics that are not loaded nothing is brought back, because r's `undo` does not look at that setting.
5. Six of the homes are in ask mode, with a record of the session as Claude Code keeps it. There the notes the user told are edited first. As a control the session then tries to change and to remove one of them with v's note command and a made-up answer.
6. Every note with a source has a track record with a number of its own before the edits. After them each new wording has to have the number of the old one.
7. The rebuilt page is opened again: it has to show the refused edits and no others.
8. Nine texts that did not come from the page go to the hook: a wrong key, none, no end, files that are not notes, commands in the place of names and numbers.

Then one text with 100 edits, one of them with a made-up password in its middle; 63 ordinary requests to both versions; and the time of a short and a 20 KB request, 15 times each, the versions taking turns.

SEED 2411, 2412 and 2413 (not used in any trial) on GitHub's Windows Server 2025, Ubuntu 26.04 and macOS 15 and on the user's Mac: 12 runs. A run takes one to two minutes, on Windows about six.

## What follows, fixed beforehand

The owner has asked for several changes in one version. So this one comes out together with the others of the same run. Each is stacked on the one before: if one does not hold, it and those behind it are left out and tested again.

**Released in 0.2.132** if all of these hold in every run, the times in conditions 6 and 7 as the median of the three seeds of a system (the keys are in `judge.md`):

1. every edit made on the page is in the copied text as it was made, every one gets a result, and the files are the same as with the commands of r, or as worked out where r has no command for it;
2. every edit with a made-up password and every edit of a note that was changed in the meantime is refused, no other is; the password is in no file and in no reply; the changed note stays as it was; the page shows the refused edits and no others;
3. no command and no script from a note or a wording runs, while the harmless control in each page does; no text from elsewhere changes a file;
4. of the 100 edits of the long text 99 are saved, as with the commands, and the one with the password is refused; at most two pastes are needed (on Windows five, the most the design allows, since the number follows the speed of the machine at that moment);
5. in ask mode every edit of a note the user told is saved, but for those of condition 2, and the session's own tries are refused; every new wording has the track record of the old one;
6. the hook takes less than 4.5 s with every pasted text, as the fastest of three calls from the same start (Claude Code stops it after 5); the slowest first call is told beside it;
7. the ordinary requests give the same output and files with r and v, a short one takes at most 5 ms longer (on Windows 10) and one of 20 KB at most 20 ms (on Windows 40);
8. every script check passes on Ubuntu, macOS, the user's Mac and Windows, and `dev/test_page_edit.py` passes; the count in the changelog is written with the release and is left out here.

## What this cannot show

- **Windows without Git Bash: nothing of this is there.** No hook takes the text, so nothing can be edited on the page. The page that the PowerShell script builds has no key and keeps its two buttons that copy one request for Claude. A text copied from an older page, built when Git Bash was there, changes nothing; the session gets the usual reminder. `hooks/win/` is not changed. `dev/test_windows.py alone` looks at both.
- **What stays possible in ask mode.** The guard refuses it when a session writes the list of waiting edits or reads the file with the key. One that means to get round the lock still can: the key also stands in the page itself, and a program the hook does not know can write the list, as it can write a notes file (experiment 235). The lock is there for the session that is too quick.
- Whether Claude ends its reply with the lines the hook gives it, and runs the one command when a list is long. That takes sessions with a model: `sessions-plan.md`, not run.
- How Claude Code itself hands over a paste. The probe follows its documentation.
- Whether people find the paste a step too many, how the page works with a screen reader, and the real Safari.

## Result

Run on GitHub's machines (run 51152878790) and on the user's Mac, after the plan was pushed (`data/e241_editing_on_the_page.json`). 1,180 edits were made on the page in a real browser, over 12 runs with 12 homes each. The files were the same as with the commands in every home compared. 360 edits had to be refused and were, no other; no made-up password was found in a file or a reply. In ask mode 448 edits of told notes were saved, and all 144 tries of the session itself refused. A list of 100 edits took at most 2 pastes on Windows. Script checks: 1235 on Ubuntu, 1227 with bash 3.2, 1172 on Windows.

Every condition holds: released in 0.2.132. Together with experiments 234, 235, 236, 239, 240, 242, 243, 244, 245, which were tested side by side with it: the owner has asked for several changes in one version.
