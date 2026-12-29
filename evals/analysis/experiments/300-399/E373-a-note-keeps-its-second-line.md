# Experiment 373: a note keeps its second line when folders are joined, an undo comes or a copy is made (rows 133 and 134)

Experiment 366 made a note over several lines one note on the notes page and for a change or a removal. The review of 0.2.140 found places that still go line by line (`goes-on.sh`, cases 1 to 6). The plugin writes every note on one line, so this concerns files that somebody edited by hand or a formatter wrapped.

- **Text is lost or changes its meaning (row 133).** A topic lies in both notes folders and is joined. Of two notes with the same second line the second loses it for good. A second line that only one copy has lands behind another note: "Never delete a backup" becomes "Never delete a backup except on Fridays".
- **`undo` of a save (row 134)** leaves the line that was added by hand, and it then hangs on the note above. Found while building: `undo` of a removal can also put the note between another note and its second line.
- **The rest is not said.** Saving the words of the first line alone answers "Already saved", though the note goes on. `old-notes copy` and what Codex gets hold the first line only.

## What changes

`variant.patch` (bash) and `checks.patch`. Everything uses `whole_notes` of 366. It moves with `fact_text`, unchanged, from `note.sh` into a small part of its own, `whole.sh`, so that a Codex session need not load the whole note command; `si.sh` lists that part wherever it lists `note`. Without the move about 25 lines change.

- **Joining:** each note of the second file is compared and taken with its indented lines, written as they were. What the loaded file has stays byte for byte. If the copies hold a note once with and once without its second line, both stay: the plugin can't know which is meant.
- **`undo` of a save** whose note goes on by now changes nothing and says that the note was changed. A note that comes back never lands between another note and its second line.
- **Saving the first line again** shows the whole note and says that it goes on, with the command that changes it. Nothing is written, as before.
- **`old-notes copy` and Codex or Copilot** get the whole note, on one line.

## Compared with simpler ways

- **Do not join two files when one has an indented line** (`alternative.patch`, one line). Built and tried: no line is lost, but the topic stays in both folders, and a note that Claude removes from one stays in the other, where Claude still reads it. That is the fault that joining repairs. It fails condition 1.
- **Undo takes the added line away too.** It would delete words that the user typed and that the save did not write. To refuse is both simpler and safer.
- **Only say "this note goes on in the file" to Codex or in the copy.** As long as the repair, and the words are still missing there.
- **Leave it as a named limit.** Free, but the first fault loses text without a word.

## Fit with 371

371 (an undo that is cut short, row 118) also changes undo in `history.sh`. `git apply --3way` joins the two without a conflict; without `--3way` this patch does not go on. On the joined state, bash on Linux only: this probe held all conditions with seed 37397, with 371 on both sides; `test_si.py` 1656 of 1656; the probe of 371 held with seeds 84 and 85, with this change on both sides. With this change on one side only, its condition 3 fails, because replies about notes with a second line differ on purpose. **When both are joined,** both probes run once more like this, on every system, with new seeds that are written down before.

## Seen before the plan

On Linux, bash 5.2, on `ebb5ac59` (the join of 0.2.140):

- `goes-on.sh`: every one of the cases 1 to 6 goes wrong without the change and right with it.
- **Checks:** 11 new ones; 10 fail without the change, and one asks that nothing is added for a note of one line. `test_si.py` 1648 of 1648, `test_config_dir.py` 136 of 136, `test_page_edit.py` 213 of 213, `test_page.py` 811 of 811, `test_sync.py` 166 of 166, `test_team.py` 64 of 64, `test_import.py` 237 of 237, `test_track.py` 24 of 24, `test_meaning.py` 40 of 40, `test_stale.py` 18 of 18, `test_try.py` 219 of 219, `test_first_note.py` 157 of 157, `test_secret_guard.py` 520 of 520.
- **The probe:** seeds 5 and 10 held all conditions, and with an earlier form of the change seeds 5 to 9.

**What went wrong on the way,** all of it repaired before the count:

- The first probe failed condition 7: a new Codex session took 1.12 to 1.15 times as long, because the note command was loaded each time. Loading it only for a file with an indented line was fast, but broke the rule that a command names every part it can reach.
- **The first trial on GitHub** (`58e09431`): the probe held all conditions in all six jobs, seeds 37391 and 37392 (run 52357840018). Of the script checks 61 of 68 jobs passed (run 52357840082). Four failed by the rule above. Two failed because "Already saved" showed the words of the file, with its capitals, where it had shown the words given; now it does so only for a note that goes on. `docs` failed by numbers and pictures that are drawn from the repo.
- The move into `whole.sh` first forgot `own-edit`, the guard of the user's own lines in ask mode. Three checks showed it. One of the new checks now asks that every command that loads `note` loads `whole` too.

- **The second trial** (`0c144896`, runs 52363204724 and 52363204605): the probe held in all six jobs, seeds 37393 and 37394; 65 of 68 script-check jobs passed. `docs` failed as before. `test_windows.py locks` loads the parts by itself and did not know the new one; that line of the check file is changed, and it passes (run 52365431593).
- The third was `test_try.py` on Windows, "a copy that takes too long is given up": a folder `si-try.…` was left behind. **The cause is not proven.** Run again 12 times with the change and 12 times without, it never failed (same run). This change does not touch the trial of a skill, except that the command loads one more part.

**The trial on the released 0.2.140** (`b6f5ee5d`): the probe held all conditions in all six jobs, seeds 37395 and 37396 (run 52368478180). A save took 0.98 to 1.01 times as long, an undo 1.00 to 1.02, a Codex session 1.00 to 1.06. Of the script checks 67 of 68 jobs passed (run 52368478182); `docs` failed by the number of checks in the changelog only (it says 1640, 1650 ran).

## The count

`run.yml` in this folder, once, on `koen/project-thread-siaqap`. **BASE** is `137c48fd127fa5755cb3312405e6afdb0defccb5`, the released 0.2.140. b is BASE, v is b with `variant.patch`. The first job checks that the commit is BASE plus the two patches. `probe.py` runs with seeds 37301 and 37302 on Windows (Git Bash), macOS and Linux, 24 rounds each. It draws the files itself, works out what each should hold and compares every byte. The script checks run beside it, by a copy of `checks.yml` in which only the name, the trigger, the group and the scope (always all) are changed.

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
9. On that commit every job of the script checks passes, except `docs`, which may fail by the number of checks in the changelog only. A crash of Git Bash itself (row 104) is excused once: only when a failed check of `test_sync.py` prints `no answer, exit code 2147483652`. That job is run again whole, once, and then has to pass. The same holds for `test_try.py` on Windows when its only failed check is the one named above and the only thing wrong is a folder `si-try.…` left behind.

If one fails, 373 is not released, and rows 133 and 134 stay named limits. It is judged once. A job that GitHub ends for a reason of its own is run again with the same seed.

## Result

**Passed on 2026-12-28**, judged once, with this plan on `main` (`e63020f9`). Commit `30794e0d` on `koen/project-thread-siaqap`: BASE `137c48fd` plus the two patches, which the first job of the run confirmed. No job was run twice, neither excuse of condition 9 was used, no limit was changed, no session with a model. It is in the plugin since 0.2.141, without 371, which did not pass.

[The probe, run 52376705558](https://github.com/koenrohrer/self-improve/actions/runs/52376705558): conditions 1 to 8 held in all six jobs.

| Seeds 37301 and 37302 | A save, v to b | An undo, v to b | A Codex session, v to b |
|---|---|---|---|
| Windows (Git Bash) | 0.99 and 1.00 | 0.97 and 0.97 | 1.00 and 1.00 |
| macOS (bash 3.2) | 1.00 and 1.01 | 1.00 and 0.97 | 1.02 and 1.01 |
| Linux | 1.00 and 1.00 | 1.00 and 1.00 | 1.02 and 1.01 |

Each job had 24 rounds. With each seed, on every system, b joined two folders wrongly in 23 of 24 and was wrong in all 24 when a removed note came back, when a first line was saved again, in the copy and for Codex. It left a line behind at every undo of a save whose note went on, 15 and 14 times. v did all of them as the conditions ask.

Condition 9: [every script check, run 52376705463](https://github.com/koenrohrer/self-improve/actions/runs/52376705463), on the same commit: 67 of 68 jobs passed. The one that failed is `docs`, by the number of checks in the changelog only (it says 1640, 1650 ran), as the condition allows.

**When it was joined,** `secret-checks.patch` came on top of `checks.patch`: three more checks, which the second reader asked for and which were not part of the count. A made-up secret in the second line of a note does not reach Codex, alone or named in the first line, and keeps the note out of `old-notes copy`. They pass with this change on Linux, and fail in a copy whose step with the secret guard is taken out. On the join they passed on Windows and macOS too (runs 52380277456 and 52382511256).

**Changed after the count.** A review before the release found that joining a note's lines could hide a secret from the check: behind "Kept in 1Password:" on one line it let a password through that it refuses on a line of its own, and Codex, the copy and the reply got it. Since then the lines are also checked as they stand in the file, together and each alone (`dev/drafts/label-guard/record.md`). `undo` also no longer takes a note that goes on for a saved one with the same first line. On that version every script check ran again on every system, but the probe of this experiment only on Linux, with seed 37331 against the released 0.2.140: all conditions held. It is an extra look, not a second count. With many ordinary notes the repair makes the start of a Codex session slower than 0.2.140, by more than the 1.10 that condition 7 allowed for this change alone; the times are in that record and in `docs/limits.md`.

**The time of a Codex session in the table above says less than it seems.** Found on 2026-12-29 by the second judging. The probe times saves and undos first in the same home, and 60 notes are over what stays loaded, so by then the plugin had put the topic away: the sessions it timed got no notes at all, in b and in v. The count stands as it was judged, and no limit is changed. Timed with 60 notes that are sent, on a Mac: 0.2.140 48 ms, the counted change 49; with a second line at every third note 49 and 55; with 200 notes 114 and 114. So the counted change costs next to nothing, and the slower start comes from the repair after it alone. For the same reason condition 7 "held" when the probe ran again on the changed version (0.45 to 0.47 on a Mac, seeds 37331, 37301, 37302 and 37332): it does not show the slowdown. On GitHub's Linux, macOS and Windows with Git Bash the probe held too, seeds 37341 and 37342, against the released 0.2.140 (run 52431955098, on `9b0a73ea`; after it only texts changed). The same run timed Codex with notes that are sent: 60 notes 48 and 207 ms on Linux, 74 and 417 on macOS, 236 and 272 on Windows; with a second line at every third 51 and 323, 52 and 515, 234 and 389.

## Not tested, and what stays open

- **Windows without Git Bash:** the PowerShell scripts are not changed. There all of it stays as it is.
- **A second line that is not indented, or stands behind a blank line,** is still the user's own text. When two folders are joined it stays, but not behind any note.
- **Sync, the track record and the search for related notes** still go by single lines.
- What an older version has lost by joining does not come back by itself.
- `limits.patch` changes `docs/limits.md` accordingly when it is joined.
- No session with a model, no real Codex or Copilot, and no user's own files.
