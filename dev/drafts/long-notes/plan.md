# Experiment 366: a note that goes on in the next line is one note (row 120)

A notes file can hold a note over several lines, when somebody edited it by hand, a formatter wrapped it, or Claude wrote into the file directly:

    - Deploys go through the gateway (2026-11, told by user)
      except on Fridays

The notes page shows only the first line. Removed or changed there, or by Claude with the note command, the second line stays in the file and is still loaded. When the source stands on the last line, as a formatter leaves it, the command does not find the note at all.

## What changes

`variant.patch` (bash, 17 new lines, most of them one function) and `checks.patch`, on `4348a45e`, the join of the version after 0.2.139: the released 0.2.139 (`4e614fbd`) with, among others, the repairs of rows 121 and 122. It needs those first. The lines of both patches have been the same since the first trial; only the lines around them have changed. Rows 120 to 122 go to `main` together with this plan. The repairs of 121 and 122 are not released; they are in that join.

- Indented lines right behind a note belong to it. The page gets such a note as one line with its source at the end, so it shows all of it. The page's own code does not change.
- When such a note is changed or removed, on the page or by Claude's command, it is made one line first. So all of it goes, and the history has all of it. **Undo is not touched:** it brings the whole note back, on one line.
- Other notes of the file keep their lines. Looking at the page changes no file.
- In a repo's `CLAUDE.local.md`, an indented list belongs only to a line that is a note itself. A list of the user's own stays theirs.

## Compared with smaller and larger ways

- **The page only says that the note goes on in the file, and refuses to change it there** (`alternative.patch`). Built and tried: nothing is left behind any more, but the page still hides the words, and the user has to open the file. It is about as long as the repair, so it saves nothing.
- **Join all such notes when the page is built.** Shorter still, but it would rewrite the user's file because somebody looked at it.
- **Undo gives the lines back as they were.** It needs a new kind of entry in the history and changes in undo, where 364 works. The words are the same; only the line breaks are lost.

## Fit with 364

364 rewrites undo in `history.sh` and `si.ps1`. This change is in `note.sh`, `page.sh` and `page-edit.sh`. 47cccba and the first form of this patch go onto `bf901fce` without a conflict. On Linux an earlier draw of the probe held conditions 1 to 6 there with seeds 4 and 7.

## Seen before the plan

On Linux, bash 5.2:

- **The probe** in the form of this plan, with 14 rounds in place of 20: seeds 36693, 8 and 9 held all conditions. Without the change something was left behind or nothing happened in 11 or 12 cases per seed.
- **What the probe got wrong first:** it drew too few notes without a source, did not find Git Bash on Windows, and once expected Claude's command to find a note without a source, which it does not do in b either. The last one failed conditions 2 and 3 on all three systems with seed 36693 (run 52018429253). All three are repaired in the probe; the change is the same.
- **A fault that is there without the change too:** the last note of a file goes, a blank line stands before it, and the file has no line end after its last line. Undo then brings the note back without that blank line, and with a line end (seed 36694, run 52019031555; seen in b by hand). No word is lost. The probe no longer draws such files, and this change leaves it as it is.
- **A first form** built the page 1.11 times as slowly. It now looks first whether a file has an indented line at all: 1.01 to 1.05 times.
- **On the repaired commit** (8aa4d3fa): the probe as it stands here, 24 rounds, seed 36695, held all seven conditions, the page 1.00 and replacing 1.03 times as long; "long note" passed 6 of 6, and 1 of 6 without the change. The release thread read the first form and ran it on a Mac with 24 rounds and a seed of its own: all seven held.
- **The alternative** with seed 5: it fails conditions 1 to 3, as it has to.
- **Script checks** (on `47cccba`): `test_page_edit.py` 201 of 201, `test_page.py` 810 of 810, `test_si.py` 1603 of 1603, `test_sync.py` 155 of 155, `test_team.py` 64 of 64, `test_import.py` 235 of 235. The first form made `si.sh` longer than the 600 lines a check allows, so the function stands in `note.sh`. Of the six new checks in `test_page_edit.py` five fail without the change; the sixth asks that the page has no script errors.

On GitHub's machines, run 52019596284 (on 47cccba), seeds 36696 and 36697: all seven conditions held in all six jobs, on Windows (Git Bash), macOS (bash 3.2) and Linux. Building the page took 0.99 to 1.03 times as long, replacing a note 1.00 to 1.02 times. The script checks of BASE without this change passed in all 66 jobs (run 52021986308, on f01172e4), `docs` included. With both patches all 66 passed too (run 52025033061, on 3f5a84a2). These were trials; condition 8 counts on the final BASE.

The probe on that commit, run 52025033017, seeds 36690 and 36691: all seven conditions held in all six jobs. Building the page took 0.99 to 1.03 times as long, replacing a note 0.99 to 1.02 times.

**On the BASE of the count** (`4348a45e`): the probe held all seven conditions in all six jobs, with seeds 36688 and 36689 on Windows (Git Bash), macOS and Linux (run 52318498343). The page took 1.00 to 1.04 times as long, replacing a note 1.00 to 1.02 times. Its first job found the commit to be BASE plus the two patches. On Linux, on `9c8e1314`, which has the same plugin and the same `test_*.py`: `test_page_edit.py` 213 of 213 and `test_si.py` 1620 of 1620 with this change; without it five of the six "long note" checks fail.

**The page edit checks beyond Linux** (`test_page_edit.py`, Chrome; since the join `checks.yml` runs them on all three systems), run 52030231888, on `67e30e89`: with this change 208 of 208 on macOS and 205 of 205 on Windows with Git Bash, without it 202 of 202 and 199 of 199. Before that, four failed on Windows (run 52029212919). All four were faults of the check file, repaired in `67e30e89`; nothing in the plugin was changed for them. Two started the guard by a path of backslashes only, which the plugin's hooks never do. One gave an edit a path as no page writes it. One looked for the page's renewal after it had already come: with a paste made 6 seconds slower the old check file fails the same way on Linux, and the repaired one passes.

## The count

`run.yml` in this folder, once, on `koen/project-thread-siaqap`. **BASE** is `4348a45efd8bd00cbddb0a0102309e90894f5f26`, on `koen/project-thread-gzlx75`, where nothing is rewritten. It holds the released 0.2.139. The count starts only after every job of `checks.yml` has passed on BASE itself (run 52318233529), except `docs`, which fails there by the number of checks in the changelog. b is BASE, v is b with `variant.patch`. `probe.py` runs with seeds 36601 and 36602 on Windows (Git Bash), macOS and Linux. It makes 24 pairs of files per seed and works out by itself what each file should hold and compares every byte. The script checks run beside it, by a copy of `checks.yml` in which only the name, the trigger, the group and `scope` (always everything) differ. They run on **the same commit as `run.yml`**: BASE with `variant.patch` and `checks.patch` applied, plus plans and the two workflow files. The first job of `run.yml` checks that the plugin, the checks in `dev/` and `checks.yml` are exactly that; if not, nothing is measured.

## What follows, fixed beforehand

It passes when all of these hold on every system and with every seed. `probe.py` judges 1 to 7.

1. The page is given every note whole and nothing of the user's own in a repo's file. Building it changes no notes file.
2. After a change or a removal, from the page or by the command with a part of the note's last line, the whole note is changed or gone and every other byte of the file is as it was.
3. The undo of it brings the whole note back in its place, on one line, and every other byte is as it was.
4. b leaves something behind or does nothing at least once.
5. Files without such notes: the notes, the history, the log and every reply are the same in b and v.
6. Building a page of 240 notes and replacing a note take at most 1.10 times as long, by the median of 40 pairs (12 on Windows), b first and v first by turns.
7. Enough was seen: 3 of each kind of note (one line behind the source, wrapped by a formatter, a list, a tab, without a source), 3 files with Windows line ends, 3 changes, removals, undos, uses of the command, and files of a repo with a list of the user's own. If only this fails, the run counts for nothing, and a new seed needs a new plan.
8. On that commit every job of the script checks passes, except `docs`, which may fail by the number of checks in the changelog only. A crash of Git Bash itself (row 104) is excused once: only when a failed check of `test_sync.py` prints `no answer, exit code 2147483652`. That job is run again whole, once, and then has to pass.

If one fails, 366 is not released and row 120 stays a named limit. It is judged once. A job that GitHub ends for a reason of its own is run again with the same seed. When it is joined with 364 or 360, the probe runs once more on the joined commit, with new seeds that are written down before.

## Result

**Passed on 2026-12-28**, judged once, with this plan on `main` (`8cb5d401`). Commit `1e823e2a` on `koen/project-thread-siaqap`: BASE `4348a45e` plus the two patches, which the first job of the run confirmed. No job was run twice, no limit was changed, no session with a model. It is **not released**; it goes into the version after 0.2.139.

[The probe, run 52327013193](https://github.com/koenrohrer/self-improve/actions/runs/52327013193): conditions 1 to 7 held in all six jobs.

| | b left something behind or did nothing | Building the page, v to b | Replacing a note, v to b |
|---|---|---|---|
| Windows (Git Bash), seeds 36601 and 36602 | 21 and 20 times | 1.00 and 1.01 | 1.00 and 1.02 |
| macOS (bash 3.2) | 21 and 20 | 1.00 and 1.01 | 1.06 and 1.02 |
| Linux | 21 and 20 | 1.02 and 1.03 | 1.01 and 1.02 |

Each seed had 24 pairs of files with 36 or more changes, 35 or more removals and 72 undos. v did every one of them as conditions 1 to 3 ask.

Condition 8: [every script check, run 52327013048](https://github.com/koenrohrer/self-improve/actions/runs/52327013048), on the same commit: 67 of 68 jobs passed. The one that failed is `docs`, by the number of checks in the changelog only (it says 1605, 1622 ran), as the condition allows.

**Still to do when it is joined:** both patches and `limits.patch`, which names in `docs/limits.md` what stays open. When 360 or 364 is in the same version, the probe runs once more on the joined commit, with seeds written down before.

## Not tested, and what stays open

- **Windows without Git Bash:** the PowerShell scripts are not changed. The page there still shows the first line only, and Claude's command still leaves the rest.
- **A line that goes on without being indented, or behind a blank line,** is still taken for the user's own text: not shown, and it stays.
- **A note that was saved and wrapped later:** the page can offer Undo for that save, and the plugin then refuses, because the line is not there as it was saved.
- **Ask mode, the user's own words under a note "found by Claude".** When such words have no source, they now go when Claude removes that note with `--ok`, without an answer from the user. Before, they stayed behind in the file. The reply names all the words, and undo brings them back. When the second line itself says "told by user", the note command now asks for the user's answer first, which it did not before. Both seen by script.
- **Ask mode against shell commands and file edits** still goes by the single line: a second line without a source is not protected there.
- **Sync, the track record, the search for related notes and the counts on the home screen** still go by single lines.
- **Undo gives back one line,** not the line breaks.
- No session with a model, and no user's own files.
