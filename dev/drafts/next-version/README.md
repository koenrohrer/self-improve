# The version after 0.2.136: what the final join needs

Written on 2026-12-25, before 0.2.136 was released. Nothing here is counted. The provisional join is the branch `side/next-join`, on the 0.2.136 stack `0cd1d763`. It holds experiments 295, 296, 297, 299, 300, 301 (a time limit of 15 seconds) and `side/small-136b`.

**290 and 298 are not in 0.2.136:** each failed one condition of its count. The join was built on a stack that held both, and 295 (the brackets) and 296 (`try_cp`, `try_private`, and the same in PowerShell) need them. So both come with this version, as second attempts: experiment 303 for 298, first in line (`dev/drafts/try-home/second.md`), and 304 for 290 (`dev/drafts/secret-brackets/second.md`). If 303 fails, 296 cannot go out as it is; if 304 fails, the part of 295 on round brackets cannot.

## The join

1. Take the released 0.2.136 from `main`, not `0cd1d763`, which still holds 290 and 298. Merge the released commit into `side/next-join`, so that both stay in. Then read `git diff <released> side/next-join -- plugin` once from top to bottom: it has to hold the changes of 290 and 298 (`E290-variant.patch`, `E298-variant.patch`) and those of this version, and nothing else. Look at each conflict; nobody else's text goes.
2. Three places need care:
   - `secret-guard.sh`: 295's `own_word` stays in place of the shortcut that 293 got late. The shortcut would undo 295 for ids in closed arguments.
   - `lib/try.sh`: 298's repair `try_cp` is used in `try_git` and in the normal copy, `TRY_GONE=""` is set before it, and in Git Bash `try_large` leaves links out and lists them.
   - `docs/limits.md`: both texts of each conflict stay.
3. In each plan, probe job and judge put the commit of the join for v, and the released 0.2.136 for r. 301 compares two limits: its r is the join with 7 seconds, its v the join with 15 (five files differ, no more).
4. The jobs of the eight experiments go into `checks.yml` from the `run.yml` of each plan. 299 needs `CASES` 1470, 441 (Git Bash) and 392 (PowerShell), for its 49 kinds.
5. The plans, probes and judges are on `main` before the count. Then one trial with trial seeds, one count.

Count seeds, none used so far: 295: 8304 to 8306. 296: 7421 to 7423 (large projects) and 7431 to 7433 (Windows without Git Bash). 297: 9701 to 9703. 299: 8991 to 8993. 300: 9711 to 9713. 301: 9721 to 9723. 303: 7441 to 7443. 304: 8331 to 8333.

The phrases for the count of 299 lie sealed in the project's files (`next-version/phrases-count.json`). Nobody who works on the word list opens them. They are put beside `dev/drafts/last-word/probe.py` for the count and not before.

## Texts for the work list

"Done when" stays as it is in every row. `{{...}}` comes from the judges of the counts. Rows 3 and 40 are written by the release of 0.2.136 from the count of 292 and need nothing here, unless that count fails.

- **Row 13**, only after the counts of 291, 297, 300 and 301: put "accepted by the owner" in place of "part done", and end the state with: "Since {{N}} the plugin's own saves stop too when the check gives no answer (experiment 300), and so do file edits of `CLAUDE.local.md` (experiment 297). The check has 15 seconds instead of 7 in Claude Code (experiment 301); Copilot keeps 7, because it waits only 10. **Accepted by the owner on 2026-12-25, as a named limit:** what a shell command writes while the check is broken or too slow goes through unchecked. Stopping it would stop all shell work."
  If 301 fails, its sentence is left out and the row says what the count showed.
- **Row 23**, needs no count: "**accepted by the owner on 2026-12-25, not done.** Experiment 224: no difference shown for rules used in one repo, 48 of 48 in all three arms, 40 stand-in sessions each. The built-in memory was played from its documentation, because its own wording is not public. The comparison with the real one is not made: it would cost about 120 sessions and change nothing for users."
- **Row 41**, only after the counts of 291, 297 and 300: as row 13, without the sentence on 301.
- **Row 50**, only after the count of 292: put "accepted by the owner" in place of "part done", and "**Accepted by the owner on 2026-12-25, as named limits:**" in place of "**Not met:**" in front of the folder reached through a link or a short name and the others named there.
- **Rows 64, 68, 69** (295), **65, 66, 67** (299), **70** and the numbers that `side/stack-136` gave to later rows (72, 73): their experiments' plans have the text. The numbers are looked up in the released list first.

## Experiment 284 (row 12)

Its plan and its `world.py` name 0.2.135 (`2f6c770c`), and 0.2.136 changes the check for secrets. Before the first session, put the version that is installed then into both: in `E284-old-secrets-in-the-notes.md` the line "**v:**" and the sentence on what the scan names, in `E284-set/world.py` line 4 and `ARMS`. Then run `try.py` again, since the sentence is about what that version's scan names. That is a change before any session, so the plan stays valid. The same holds for 282 and 283, which name the same commit; 283 also has a patch on top that must still apply.

## What cannot be tested here

- A real Copilot chat, Windows 10 and 11, a computer whose administrator limits PowerShell.
- A real session with a model for any part of this version.
- On the owner's Mac: bash 3.2 and the timings at rest, as far as the plans ask for them.
