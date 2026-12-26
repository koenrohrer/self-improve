# The version after 0.2.138: what is joined

Begun on 2026-12-26 on `koen/project-thread-gzlx75`, on the released 0.2.138 (`881a7759`). It will be 0.2.139. No release is planned until some of the parts that are still open have passed. A part goes in only when its own deciding run has passed.

| Experiment | What | Files under `plugin/` | State |
|---|---|---|---|
| 341 | the notes page shows the nearest notes when none has every word | the notes page | passed, joined with its script checks. Texts: `dev/drafts/notes-page-nearest/texts.md`. The line in `skills/notes-page/SKILL.md` came with the join and no count covers it. The page may grow by 96 bytes more |
| 326 (row 74) | the check for secrets takes about half the time on long text full of quotes | `hooks/secret-guard.sh` | passed its count (`4d8380e0` on `ci/result-326`), the second judging is still to come; joined from `third.patch`. Texts: `dev/drafts/slow-checks/texts.md` there. The comparison of the made-up texts is run again on the join, for the first time in Git Bash too |
| none (row 107; 106 in the test week's report) | the log says that a new skill was not tried, and why, where there is no sandbox or no copy; until now it said "tried in a copy, 1 commands not tried" | `hooks/lib/try.sh`, `hooks/win/try.ps1` | a small repair without a count of its own, to be named that way in the changelog. Checks in `test_try.py` and `test_windows.py`; without the repair they fail |

Not in it:

- **Row 100** (a shorter line for a starting subagent): the line stays as it is; its experiment 347 is drafted and not run (`dev/drafts/worker-line/plan.md`). Only the wrong comment in `hooks/lib/rules.sh` is put right here, which changes nothing a session gets.
- **321, 325, 344** (second try at 332) **and 345** (second try at 329): each comes in if it passes.

For the release commit: the changelog text of 341 is in its `texts.md`; the number of script checks has to be counted again; E341 has to go into `evals/data/results.json`, and first words 53 of 60, with the 43 and 10 of 60 beside it, into `dev/SCOREBOARD.md`.
