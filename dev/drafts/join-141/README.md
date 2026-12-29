# The version after 0.2.140: what is joined

Begun on 2026-12-28 on `koen/project-thread-gzlx75`, on the released 0.2.140 (`137c48fd`). It will be 0.2.141. An experiment goes in only when its own deciding run has passed, with its plan on `main` before that run.

| Part | What | Files under `plugin/` | State |
|---|---|---|---|
| none (rows 130 and 131) | a note cannot take the name `self-improve-index`, where it was lost; the secret guard in bash stays fast on commands with many slashes or much text in front of the folder's name | `hooks/lib/note.sh`, `hooks/win/si.ps1`; `hooks/secret-guard.sh` | repairs without an experiment of their own, up to `8f1b6a4f`, joined as one merge, `14e48d16`: `git revert -m 1` on it takes both out |
| none (row 136) | "Your Agent" instead of "Claude" on the notes page, in the description, the front page, the guides and their pictures; approved by the owner on 2026-12-28 | the notes page's template and `notes-page.ps1`, both `plugin.json` | text and pictures only, no experiment, up to `6822b0ab`, joined as `c96dfb42`. `dev/build.py` strips more blanks now: a change of `dev/notes-page.src.html` is rebuilt with that one; 175 bytes are left |
| none (row 136), taken out again | the welcome after an install, and the refusal for a team's `CLAUDE.local.md`, said "your agent" | none any more | `de7e795a`, reverted as `b014884d`: its test with a real model has not run. The welcome and the refusal say "Claude" as in 0.2.140 |
| 373 (rows 133 and 134) | a note keeps its second line when two folders are joined, an undo comes or a copy is made | new `hooks/lib/whole.sh`; `agents.sh`, `history.sh`, `layers.sh`, `note.sh`, `old-notes.sh` in `hooks/lib/`; `hooks/si.sh` | passed its count on 2026-12-28, record on `main`, confirmed by a second judging. Joined as `91419c92`, and `cfe571e8` with three more checks that were not counted. `git revert cfe571e8 91419c92` takes it out |
| 376 (row 138) | on Windows without Git Bash a save that is ended while it writes leaves the old notes file or the new one | `hooks/win/si.ps1` | passed its count on 2026-12-28, record `72e7792b`; confirmed by a second judging. Joined as `a258b8be`; `git revert a258b8be` takes it out |
| none (review of 0.2.141, findings 1 to 4) | a word in front of a note, such as its topic, no longer hides a secret from the check; `undo` leaves a note alone that goes on and has the same first line | in `hooks/lib/` `agents.sh`, `history.sh`, `import.sh`, `note.sh`, `old-notes.sh`, `own.sh`, `page.sh`, `whole.sh`; `hooks/win/si.ps1`, `hooks/win/apps/copilot.ps1` | no counted experiment, record in `dev/drafts/label-guard/record.md`. `7609ad2b`, joined as `dd6f3e74`; needs 373 |
| none (row 140, and the temporary file of 376) | git is asked for `CLAUDE.local.md` in any capitals; nothing in a repo can lead the new file of 376 elsewhere, and git ignores that file | `hooks/lib/switches.sh`, `hooks/win/si.ps1`, `skills/doctor/SKILL.md` | no counted experiment. `509e2af6` on `8c4d3f7a`, joined as `40b27917`; needs 376 |
| none (rows 132, 137 and 139) | the check of the lock's order is repaired, and the Windows checks say where they found a bash | none | `309fcd50`, joined as `e4453e4a` |

**Checked on 2026-12-28 at `70db19a6`:** GitHub's full run, 67 of 68 (run 52368414249): only `docs`, over the number of checks in the changelog (says 1640, ran 1642). `dev/drafts/slashes-131/compare.py` against the released 0.2.140, seeds 14101 and 14102, on Linux: 0 of 80,000 answers differ. With the released plugin exactly the five new checks fail that Linux can run (two for row 131, by their time; three for row 130).

**With row 136, at `ed86d9a5`:** GitHub's full run 52372229809. First attempt 66 of 68: `docs`, as above, and `copilot-windows (hooks 7)`, where one of 512 checks failed, "neither bash nor Claude Code is on this machine": the job puts every bash away before the test, and this time the test still found one. Which one, the test does not say, so the cause is not known. The machine image and the test were the same as in the run before, where it passed. The failed jobs ran once more on the same commit: that job passed, only `docs` was left. On Linux `dev/test_page.py` 811 of 811, `dev/test_page_edit.py` 213 of 213, and the page's template built anew is the same to the byte.

**With 373 and main `b30c20e3`, at `ab12f0d2`:** GitHub's full run 52380277456, 67 of 68 at the first attempt, only `docs` as above (says 1640, ran 1654). The three checks from `secret-checks.patch` ran on Windows for the first time there, the two in `test_si.py` on macOS too, and passed. The third is in `test_config_dir.py`, which the full run does not start on macOS; it ran there once by itself: 137 of 137 (run 52382511256, same plugin). `docs/limits.md` was settled by hand, because row 136 had changed two of the lines that `limits.patch` rewrites; the change under `plugin/` is the counted one, unchanged.

**Once more for 376, written down before the run:** its plan asks for the probe and every script check on the joined commit. b is this commit without `variant.patch` of 376, v is this commit; `probe.py` with seeds **37621 and 37622**, PowerShell 5.1 and 7 on Windows and 7 on Linux, and the limits of the plan. If a condition fails, it is told and nothing is released.

**What that run showed,** at `17683649`: the probe held all conditions in all six jobs (run 52405722261), no file lost in 1,870 stops, 68 in 2,766 without the change, a save at most 1.08 times as long. Every script check, run 52405720383: 67 of 68 at the first attempt, only `docs` over the changelog's number (says 1640, ran 1654). `test_config_dir.py` ran in `mac-rest` for the first time, 137 of 137, so the three checks of `secret-checks.patch` are shown on macOS and Windows.

**What touches `plugin/hooks/win/`:** only `si.ps1`, by row 130 (one name in a list) and by 376 (`Write-Note`). Row 131 and 373 are bash only. Row 136 changes `skills/notes-page/scripts/notes-page.ps1`.

**The draft of the release** is `release.md` in this folder.

**For the release draft:** `mac-rest` in `checks.yml` runs `test_config_dir.py` too from now on; it shows with the next full run. Rows 118 (371 did not pass), 133 and 134 (repaired in bash) are corrected in the draft, unless `main` has done it by then.

**Once more after the review, written down before the run:** the probe of 376 with seeds **37631 and 37632** and the limits of its plan, and every script check. v is this commit. `variant.patch` can no longer be taken off, because the repair of the temporary file changed the same lines, so b is v with `old-way.patch` of this folder: `When-Free` and `Write-Note` as they were before 376, everything else as in v. If a condition fails, it is told and nothing is released.

**What that run showed,** at `e6dde62c`: the probe held all conditions in all six jobs (run 52424989948), no file lost in 1,903 stops, 78 in 2,897 with the old way, the file seen missing for a blink once, a save at most 1.10 times as long. Every script check, run 52424988302: 67 of 68 at the first attempt. Only `docs` failed, over what the release commit writes: 373 and 376 in the changelog, the experiments page, the evidence pictures, and the number of checks (1,678 ran). On Linux here the reviewer's scripts and `label-guard/count.py` gave the numbers of its record on the joined version.

**Left out for good:** 371 did not pass its count (2026-12-28). Row 118, an undo that is cut short, stays a known limit.

The changelog text for row 136 is in `dev/drafts/your-agent/texts.md`.
