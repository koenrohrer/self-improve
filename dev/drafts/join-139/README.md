# The version after 0.2.138: what is joined

Begun on 2026-12-26 on `koen/project-thread-gzlx75`, on the released 0.2.138 (`881a7759`). It will be 0.2.139. No release is planned until some of the parts that are still open have passed. A part goes in only when its own deciding run has passed.

| Experiment | What | Files under `plugin/` | State |
|---|---|---|---|
| 341 | the notes page shows the nearest notes when none has every word | the notes page | passed, joined with its script checks. Texts: `dev/drafts/notes-page-nearest/texts.md`. The line in `skills/notes-page/SKILL.md` came with the join and no count covers it. The page may grow by 96 bytes more |
| 326 (row 74) | the check for secrets takes about half the time on long text full of quotes | `hooks/secret-guard.sh` | passed, judged twice, joined from `third.patch`. Texts: `dev/drafts/slow-checks/texts.md`. Compared again on the join: 0 of 12,000 made-up texts with another answer on Windows with Git Bash, macOS and Linux (seeds 7 to 9, run 51897837058), and 0 of 12,000 new ones in Git Bash (seeds 21 to 23, run 51899286422). The guard's own checks: 492 of 492 on all three |
| none (row 107) | the log says that a new skill was not tried, and why, where there is no sandbox or no copy; until now it said "tried in a copy, 1 commands not tried" | `hooks/lib/try.sh`, `hooks/win/try.ps1` | a small repair without a count of its own, to be named that way in the changelog. Two new checks in `test_try.py`, and two in `test_windows.py` for each PowerShell. Without the repair just these fail, 2 and 4 (run 51898411430) |

**Every check on GitHub's machines:** 61 of 61 jobs passed on `111f07cb` (run 51903651670, 2026-12-26, uncounted): Linux, macOS, Windows with and without Git Bash, and the notes page in Chrome. They have to run again on the release commit, and before that with 350.

Not in it:

- **Row 100** (a shorter line for a starting subagent): dropped, agreed by the owner. Only the wrong comment in `hooks/lib/rules.sh` is put right here, which changes nothing a session gets.
- **350**, a gap in the sandbox of 0.2.138 (`try_box` in `hooks/lib/try.sh`): being built on this join. The release waits for it.
- **321, 344** (second try at 332), **345** (second try at 329) **and 348**: each comes in if it has passed by then; none holds the release up.

For the release commit: the changelog text of 341 is in its `texts.md`; the number of script checks has to be counted again; E341 has to go into `evals/data/results.json`, and first words 53 of 60, with the 43 and 10 of 60 beside it, into `dev/SCOREBOARD.md`.
