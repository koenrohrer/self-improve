# Experiment 373: a note keeps its second line when folders are joined, an undo comes or a copy is made (rows 133 and 134)

Experiment 366 made a note over several lines one note on the notes page and for a change or a removal. The review of 0.2.140 found places that still go line by line (`goes-on.sh`, cases 1 to 6). The plugin writes every note on one line, so this concerns files that somebody edited by hand or a formatter wrapped.

- **Text is lost or changes its meaning (row 133).** A topic lies in both notes folders and is joined. Of two notes with the same second line the second loses it for good. A second line that only one copy has lands behind another note: "Never delete a backup" becomes "Never delete a backup except on Fridays".
- **`undo` of a save (row 134)** leaves the line that was added by hand, and it then hangs on the note above. Found while building: `undo` of a removal can also put the note between another note and its second line.
- **The rest is not said.** Saving the words of the first line alone answers "Already saved", though the note goes on. `old-notes copy` and what Codex gets hold the first line only.

## What changes

`variant.patch` (bash, 23 lines in, 17 out, one new function, of one line) and `checks.patch`. Everything uses `whole_notes` of 366.

- **Joining:** each note of the second file is compared and taken with its indented lines, written as they were. What the loaded file has stays byte for byte. If the copies hold a note once with and once without its second line, both stay: the plugin can't know which is meant.
- **`undo` of a save** whose note goes on by now changes nothing and says that the note was changed. A note that comes back never lands between another note and its second line.
- **Saving the first line again** shows the whole note and says that it goes on, with the command that changes it. Nothing is written, as before.
- **`old-notes copy` and Codex or Copilot** get the whole note, on one line.

## Compared with simpler ways

- **Do not join two files when one has an indented line** (`alternative.patch`, one line). Built and tried: no line is lost, but the topic stays in both folders, and a note that Claude removes from one stays in the other, where Claude still reads it. That is the fault that joining repairs. It fails condition 1.
- **Undo takes the added line away too.** It would delete words that the user typed and that the save did not write. To refuse is both simpler and safer.
- **Only say "this note goes on in the file" to Codex or in the copy.** As long as the repair, and the words are still missing there.
- **Leave it as a named limit.** Free, but the first fault loses text without a word.

## Seen before the plan

On Linux, bash 5.2, on `6fc142c1` (the join of 0.2.140):

- `goes-on.sh`: every one of the cases 1 to 6 goes wrong without the change and right with it.
- **Checks:** 10 new ones; 9 fail without the change, and the tenth asks that nothing is added for a note of one line. `test_si.py` 1647 of 1647, `test_config_dir.py` 136 of 136, `test_page_edit.py` 213 of 213, `test_page.py` 811 of 811, `test_sync.py` 165 of 165, `test_team.py` 64 of 64, `test_import.py` 237 of 237, `test_track.py` 24 of 24, `test_meaning.py` 40 of 40, `test_stale.py` 18 of 18. All but `test_si.py` and `test_config_dir.py` ran on the finished change or on the one before its last edit, which touches only what Codex gets.
- **The probe:** seeds 5 to 9 held all conditions in the end. Its first run failed condition 7: a new Codex session took 1.12 to 1.15 times as long, because the whole part with the note command was loaded each time. Now it is loaded only when a file has an indented line: 0.98 to 1.02 times.

**On GitHub's machines:** the trial with seeds 37391 and 37392 is to come; its result goes here.

## The count

`run.yml` in this folder, once, on `koen/project-thread-siaqap`. **BASE** is the commit of the released 0.2.140; until it is released, `run.yml` names `ebb5ac59`, the tip of the join, and only the trials use it. b is BASE, v is b with `variant.patch`. The first job checks that the commit is BASE plus the two patches. `probe.py` runs with seeds 37301 and 37302 on Windows (Git Bash), macOS and Linux, 24 rounds each. It draws the files itself, works out what each should hold and compares every byte. The script checks run beside it, by a copy of `checks.yml` in which only the name, the trigger, the group and the scope (always all) are changed.

## What follows, fixed beforehand

It passes when all of these hold on every system and with every seed. `probe.py` judges 1 to 8.

1. A topic in both folders: the loaded file keeps every byte, each note of the other that is not there word for word comes behind it with all of its lines, and the other file is gone.
2. `undo` of a save: without an added line only that note goes; with one nothing changes and the reply starts with "Not undone:". A note that comes back stands behind the lines of the note above.
3. The first line saved again: the reply shows the whole note and says that it goes on, and the file is the same. Put in place of another note, that one goes and the reply shows the whole one that stays.
4. `old-notes copy` copies each missing note whole, once; afterwards none is missing; `undo` takes the copies out; the old file is the same.
5. A new Codex session gets each note whole and once.
6. Files with notes of one line only: the notes, the history and every reply are the same in b and v.
7. A save, an undo and the start of a Codex session take at most 1.10 times as long, by the median of 40 pairs (12 on Windows).
8. Enough was seen: 3 of each kind the probe counts, and b goes wrong at least once in each of the six places. If only this fails, the run counts for nothing, and a new seed needs a new plan.
9. On that commit every job of the script checks passes, except `docs`, which may fail by the number of checks in the changelog only. A crash of Git Bash itself (row 104) is excused once: only when a failed check of `test_sync.py` prints `no answer, exit code 2147483652`. That job is run again whole, once, and then has to pass.

If one fails, 373 is not released, and rows 133 and 134 stay named limits. It is judged once. A job that GitHub ends for a reason of its own is run again with the same seed.

## Not tested, and what stays open

- **Windows without Git Bash:** the PowerShell scripts are not changed. There all of it stays as it is.
- **A second line that is not indented, or stands behind a blank line,** is still the user's own text. When two folders are joined it stays, but not behind any note.
- **Sync, the track record and the search for related notes** still go by single lines.
- What an older version has lost by joining does not come back by itself.
- `limits.patch` changes `docs/limits.md` accordingly when it is joined.
- No session with a model, no real Codex or Copilot, and no user's own files.
