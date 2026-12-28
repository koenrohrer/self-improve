# The version after 0.2.140: what is joined

Begun on 2026-12-28 on `koen/project-thread-gzlx75`, on the released 0.2.140 (`137c48fd`). It will be 0.2.141. An experiment goes in only when its own deciding run has passed, with its plan on `main` before that run.

| Part | What | Files under `plugin/` | State |
|---|---|---|---|
| none (rows 130 and 131) | a note cannot take the name `self-improve-index`, where it was lost; the secret guard in bash stays fast on commands with many slashes or much text in front of the folder's name | `hooks/lib/note.sh`, `hooks/win/si.ps1`; `hooks/secret-guard.sh` | repairs without an experiment of their own, up to `8f1b6a4f`, joined as one merge, `14e48d16`: `git revert -m 1` on it takes both out |
| none (row 136) | "Your Agent" instead of "Claude" on the notes page, in the description, the front page, the guides and their pictures; approved by the owner on 2026-12-28 | the notes page's template and `notes-page.ps1`, both `plugin.json` | text and pictures only, no experiment, up to `6822b0ab`, joined as `c96dfb42`. `dev/build.py` strips more blanks now: a change of `dev/notes-page.src.html` is rebuilt with that one; 175 bytes are left |
| none (row 136), stands alone | the welcome after an install, and the refusal for a team's `CLAUDE.local.md` | `hooks/si.sh`, `hooks/lib/page-edit.sh` | `de7e795a`, **waits for a test with a real model**. `git revert de7e795a` takes out these two lines and nothing else (tried) |
| 373 (rows 133 and 134) | a note keeps its second line when two folders are joined, an undo comes or a copy is made | new `hooks/lib/whole.sh`; `agents.sh`, `history.sh`, `layers.sh`, `note.sh`, `old-notes.sh` in `hooks/lib/`; `hooks/si.sh` | passed its count on 2026-12-28, record on `main`, confirmed by a second judging. Joined as `91419c92`, and `cfe571e8` with three more checks that were not counted. `git revert cfe571e8 91419c92` takes it out |

**Checked on 2026-12-28 at `70db19a6`:** GitHub's full run, 67 of 68 (run 52368414249): only `docs`, over the number of checks in the changelog (says 1640, ran 1642). `dev/drafts/slashes-131/compare.py` against the released 0.2.140, seeds 14101 and 14102, on Linux: 0 of 80,000 answers differ. With the released plugin exactly the five new checks fail that Linux can run (two for row 131, by their time; three for row 130).

**With row 136, at `ed86d9a5`:** GitHub's full run 52372229809. First attempt 66 of 68: `docs`, as above, and `copilot-windows (hooks 7)`, where one of 512 checks failed, "neither bash nor Claude Code is on this machine": the job puts every bash away before the test, and this time the test still found one. Which one, the test does not say, so the cause is not known. The machine image and the test were the same as in the run before, where it passed. The failed jobs ran once more on the same commit: that job passed, only `docs` was left. On Linux `dev/test_page.py` 811 of 811, `dev/test_page_edit.py` 213 of 213, and the page's template built anew is the same to the byte.

**With 373 and main `b30c20e3`, at `ab12f0d2`:** GitHub's full run 52380277456, 67 of 68 at the first attempt, only `docs` as above (says 1640, ran 1654). The three checks from `secret-checks.patch` ran on Windows for the first time there, the two in `test_si.py` on macOS too, and passed. The third is in `test_config_dir.py`, which the full run does not start on macOS; it ran there once by itself: 137 of 137 (run 52382511256, same plugin). `docs/limits.md` was settled by hand, because row 136 had changed two of the lines that `limits.patch` rewrites; the change under `plugin/` is the counted one, unchanged.

**To come, and the version waits for it:** experiment 376 (row 138): on Windows a save that is stopped while it writes can lose a whole notes file. It changes how `hooks/win/si.ps1` writes files. It goes in when its count has passed and the coordinator says so.

**For the release draft:** `mac-rest` in `checks.yml` runs `test_config_dir.py` too from now on; it shows with the next full run. Rows 118 (371 did not pass), 133 and 134 (repaired in bash) are corrected in the draft, unless `main` has done it by then. `de7e795a` is reverted if its test with a real model isn't done when 376 is joined; the coordinator confirms that first.

**Left out for good:** 371 did not pass its count (2026-12-28). Row 118, an undo that is cut short, stays a known limit.

The changelog text for row 136 is in `dev/drafts/your-agent/texts.md`.
