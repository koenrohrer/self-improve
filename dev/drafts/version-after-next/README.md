# The version after the next one: what is joined

Begun on 2026-12-25 on `koen/project-thread-gzlx75`. It will be 0.2.138. It stands on 0.2.137 (`79b41ee1`) and holds the patches of 313, 312, 317 and 319 and nothing else; two lines were put together by hand, the list of variables in `mode_try_skill` and the parts that `try-skill` loads. 312, 313 and 317 were counted on a base that still held 295 and 299, which are not in 0.2.137. A part goes in only when its own deciding run has passed. 0.2.138 waits for 319 and 323, because the faults they repair are in the released 0.2.137; what has not passed by then waits for a later version.

0.2.137 came to `main` as one commit. To merge it, the state it was made from (`a80379d2`) was given to git as the common base; an ordinary merge reports conflicts in 29 files that are none.

| Experiment | What | Files under `plugin/` | State |
|---|---|---|---|
| 313 (row 70) | a value taken out of a note by hand leaves the track record | `hooks/lib/track.sh`, `hooks/lib/turn.sh`, `hooks/win/track.ps1` | passed, joined. Texts: `dev/drafts/by-hand-2/README.md` |
| 312 | a small model is asked about every task with a second sentence | `hooks/lib/prompt.sh` | passed, joined (`5491d99e`). Condition 4: 56 of 57 jobs on Linux, Mac and Windows; `docs` fails only over the number of checks in the changelog, written at the release |
| 308, 322 (rows 74, 75) | a faster secret check on text full of quotes; a trial that was cut off says so | `hooks/secret-guard.sh`, `hooks/si.sh`, `hooks/lib/try.sh`, `skills/skill-upkeep/SKILL.md` | not joined: 308 failed on a command in its own test that the old bash of a Mac does not know, 322 on Windows, where the throwaway folder of a copy that was given up stayed behind. That fault is in 0.2.137 too (9 of 132 tries, told by its thread), so the check "a copy that takes too long is given up" can fail now and then on Windows. A third attempt is proposed; 0.2.138 does not wait for it |
| 314, 317 (row 76) | the trial of a new skill keeps right skills | `hooks/lib/try.sh`, `hooks/lib/try-commit.sh`, `hooks/win/try.ps1`, `hooks/si.sh` | passed in 317, joined (`cc52b5de`). 314 had failed on material that did not fit; 317 ran the same commit in 12 sessions: 11 made a skill, 11 needed. The release thread judges it again. The changelog has to say that in half of the sessions the commit was left untried, because of the word "open" (row 79) |
| 318 (row 79) | a word in quotes is no program in the trial of a new skill | `hooks/lib/try.sh`, `hooks/win/try.ps1` | withdrawn before its count, not joined; reasons in `dev/drafts/quoted-words/plan.md` at `615d7317`. Row 79 stays open, and the changelog keeps the sentence on commits left untried |
| 319 (row 81) | two holes in the secret guard, and the faults and low-risk cuts from the audit of the code | `hooks/secret-guard.sh`, `hooks/win/find-secret.ps1`, `hooks/si.sh`, 17 files in `hooks/lib/`, the notes page | passed, joined (`e886a7ce`, counted as `ffcbc94b`). Closest value: a prompt took 4.4 ms longer on one of three Macs, 5 allowed. Texts: `dev/drafts/slop-bugs/texts.md` |
| 323 (row 83) | the steps of a new skill are run only where a sandbox holds them; the owner chose this on 2026-12-26 | `hooks/lib/try.sh`, `hooks/win/try.ps1` | **not passed.** Its count broke off on the Mac before a skill was tried there; on Linux and Windows 0 of 200 projects were changed (`ff7933d9`). It stays in the join (`2380bb70`, commit `e5f884db`) until the owner has said what runs again; without a passed count that commit is reverted. Run on the join: Linux only. Texts: `dev/drafts/out-of-the-copy/texts.md` |
| 340 | the search on the notes page finds a note by its words in any order | the notes page | passed, judged twice, joined. Texts: `dev/drafts/notes-page-find/texts.md` (its "not 0.2.138" no longer holds). `test_page.py` and `test_page_edit.py` still have to run on the join |
| 327 (row 86) | the wait of five minutes on Windows when the plugin stops a program | `hooks/lib/stop.sh` | passed its count (run 51867784045), judged twice, joined. On one of four machines 31 of 100 stops took over 30 seconds; no limit covers that, and it did not come back when the parts were timed (`4c7d7cab` on `koen/project-thread-n9han0`). Text: `release.md`, worded for the sync and the team's notes |
| 328 (rows 88 to 94) | seven ways to lose a note, or to change one without a word | `hooks/si.sh`, seven files in `hooks/lib/`, `hooks/win/own.ps1`, `hooks/win/si.ps1` | passed its count (run 51873370456), judged twice, joined with its script checks. Its worktree part (a repo note taught in a worktree goes to the main folder, with the lines in `own.sh` and `own.ps1`) is out: in a repo that has only an AGENTS.md the note would make the team's rules disappear in the worktree. It stood in `12b05831` and is taken out by a revert of it. The six other repairs passed a second count without it, on `fa59ff3c` (run 51886415946, `64c3e1f7` on `koen/project-thread-9hm9ru`); its second judging is still to come. A simpler rule comes in the version after (332). The changelog leaves this first of the seven cases out. Texts: `dev/drafts/lost-notes/README.md` at `af8f0613` |
| row 101 | in ask mode without Git Bash a command run inside ~/.claude could delete notes | `hooks/win/secret-guard.ps1` | joined (`09260719`). A repair without a count of its own, and the changelog says so. Its entry in `docs/limits.md` goes, row 101 is done |
| 331 (row 99) | a line that is replaced right after a save really goes | `hooks/lib/note.sh`, `hooks/win/si.ps1` | part 1 passed its count (run 51876661391), judged twice, joined. It was counted on 328 with the worktree part. Part 2, 24 sessions with a model, passed as well and was judged twice; none of them needed the repair, so its worth is shown by script only. Text: the end of `dev/drafts/replace-after-save/plan.md` at `0a753924` |

## Where the parts meet

- 308 and 314 are both about the trial of a new skill: 308 reads the exit code of `mode_try_skill` in `si.sh`, 314 changes the trial itself. 308 takes every exit code but 0, 1 and 2 for a trial that was cut off; 314 keeps to those three (told on 2026-12-25).
- 312 and 313 share no file. Both are in hooks that run on every request or turn, and the end of a turn is close to its limit on a Mac.
- Every part writes in `dev/IMPROVEMENTS.md`, `docs/limits.md` and `CHANGELOG.md`. The records are written once, at the release.

## Tried on GitHub's Linux, Mac and Windows

313, 312 and 317 on the released 0.2.137, commit `65251440`, run 51844466700: 58 of 59 jobs passed. `docs` failed over the number of script checks in the changelog, which is written at the release. With 319 the plugin is exactly the one that was counted for it, `ffcbc94b`, on which 60 of 61 jobs passed (run 51846435114, `docs` for the same reason). When 323 or 322 is joined, all of it has to run again.

The join with 340, 327, row 101 and all of 328, worktree part included, commit `12b05831`, uncounted run 51877670859: 60 of 61 jobs passed on Linux, Mac and Windows, among them the two checks of the notes page in a browser. `docs` for the same reason. 331 was not in it yet, and the worktree part has been taken out since, so all of it runs again when 323 is in.

The list was closed on 2026-12-26: 312, 313, 317, 319, 327, 328 without its worktree part, 331, 340, row 101, and what the owner chooses for 323.

Commit `fa59ff3c`, all but 323, run 51880187077: 60 of 61 jobs passed, `docs` for the same reason. Script checks there: 1,552, and 1,543 with the bash 3.2 of a Mac.

The whole version with 323, commit `af2d719b`, uncounted run 51883100110: 60 of 61 jobs passed on Linux, Mac and Windows, with the notes page in a browser; `docs` for the same reason. The numbers of script checks are the same, 1,552 and 1,543. Since then one line of `dev/test_sync.py` has changed (from `5a0d81f7`), and nothing under `plugin/`. The release checks still run on the final commit.

The changelog and the list of what the release changes: [release.md](release.md). `docs/limits.md` and `docs/reference.md` are written for the whole version on this branch.

## Tried here, on Linux, with the older base

All four together merge without a conflict (308 at `24905558`, 314 at `cc52b5de`), in a copy that is not pushed. That says nothing about their deciding runs.

With them `check.py parts` passes 421 of 421 and `test_try.py` 206 of 206. The whole of `test_si.py` passed 1,572 of 1,572 with the older 308 (`c1536c9c`), and was not run again with the newer one.

Found this way, all three repaired since:

- 314: `hooks/lib/try.sh` has 612 lines, 600 are allowed (`dev/test_si.py`).
- 308: the check "parts: 'try-skill' loads every part it can reach" is no longer run, since the entry in `si.sh` takes more than one line.
- The next version's own join (`634eb6cb`): a check of `dev/test_import.py` cut a fixed count of lines off the guard's end, which had grown. Repaired here in `a8d55806`.

## Texts for the release

313: `dev/drafts/by-hand-2/README.md`. 312: `notice-in-passing/312/release-texts.md` in the project's files. 308: `dev/drafts/slow-checks/texts.md` on `koen/project-thread-n9han0`, its numbers still blank. 317: in the record `2f7dfe57` on `koen/project-thread-nz2rha`.
