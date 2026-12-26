# The version after 0.2.138: what is joined

Begun on 2026-12-26 on `koen/project-thread-gzlx75`, on the released 0.2.138 (`881a7759`). It will be 0.2.139. No release is planned until some of the parts that are still open have passed. A part goes in only when its own deciding run has passed.

| Experiment | What | Files under `plugin/` | State |
|---|---|---|---|
| 341 | the notes page shows the nearest notes when none has every word | the notes page | passed, joined with its script checks. Texts: `dev/drafts/notes-page-nearest/texts.md`. The line in `skills/notes-page/SKILL.md` came with the join and no count covers it. The page may grow by 96 bytes more |
| 326 (row 74) | the check for secrets takes about half the time on long text full of quotes | `hooks/secret-guard.sh` | passed, judged twice, joined from `third.patch`. Texts: `dev/drafts/slow-checks/texts.md`. Compared again on the join: 0 of 12,000 made-up texts with another answer on Windows with Git Bash, macOS and Linux (seeds 7 to 9, run 51897837058), and 0 of 12,000 new ones in Git Bash (seeds 21 to 23, run 51899286422). The guard's own checks: 492 of 492 on all three |
| none (row 107) | the log says that a new skill was not tried, and why, where there is no sandbox or no copy; until now it said "tried in a copy, 1 commands not tried" | `hooks/lib/try.sh`, `hooks/win/try.ps1` | a small repair without a count of its own, to be named that way in the changelog. Two new checks in `test_try.py`, and two in `test_windows.py` for each PowerShell. Without the repair just these fail, 2 and 4 (run 51898411430) |
| 344 (rows 88, 94, 103) | a repo note from a worktree goes to the main folder where that has notes already; ask mode watches that file from the worktree; an empty `CLAUDE.md` counts as none | `hooks/si.sh`, `hooks/lib/note.sh`, `own.sh`, `switches.sh`, `hooks/win/own.ps1`, `si.ps1` | passed its count on 0.2.138, judged twice. Joined from the difference between `2707c2d5` and `521e7059`, which is its `variant.patch` and the corrected `checks.patch`; `4e1959e3` had an older `test_windows.py` and was not used |
| 345 (rows 87, 104) | with `CLAUDE_CONFIG_DIR` set the plugin works in the folder Claude Code uses, and asks about notes that older versions left in `~/.claude` | 24 files, with the new `hooks/lib/config-dir.sh` and `old-notes.sh` | passed its count on `dfe7483f`, which is this join without 344, judged twice. Its six commits up to `00863014` are one merge here, `d869622a`: `git revert -m 1 d869622a` takes them out together. No line under `plugin/` was merged by hand, so no probe was run again. Tried by hand on Linux with 344: with the variable set, a note from a worktree goes to the main folder's file, and ask mode refuses the command that would delete that file |

**Every check on GitHub's machines:** 61 of 61 jobs passed on `111f07cb` (run 51903651670, 2026-12-26, uncounted): Linux, macOS, Windows with and without Git Bash, and the notes page in Chrome. That was before 344. With 344, on `1397e791` (run 51910874832): 60 of 61. Only `docs` failed, over the number of script checks in the changelog, which is written at the release (says 1552, ran 1571). With 345, so far on Linux alone and not on GitHub: everything passes but that number (`test_config_dir.py` 100 of 100, `test_si.py` 1571 of 1571, sync with 20 series 155 of 155). They have to run again with 350 and on the release commit.

Not in it:

- **Row 100** (a shorter line for a starting subagent): dropped, agreed by the owner. Only the wrong comment in `hooks/lib/rules.sh` is put right here, which changes nothing a session gets.
- **350**, a gap in the sandbox of 0.2.138 (`try_box` in `hooks/lib/try.sh`): being built on this join. The release waits for it.
- **348, 351** (passwords in plain words) (front matter in `CLAUDE.md`): each comes in if it has passed by then; none holds the release up.

For the release commit: the changelog text of 341 is in its `texts.md`; the number of script checks has to be counted again; E341 has to go into `evals/data/results.json`, and first words 53 of 60, with the 43 and 10 of 60 beside it, into `dev/SCOREBOARD.md`.
