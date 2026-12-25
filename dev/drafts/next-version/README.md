# The version after 0.2.136: what the final join needs

Written on 2026-12-25. Nothing here is counted. The join is the branch `side/next-join`; since `260b93af` it stands on the released 0.2.136 (`0f8c3267`). It holds experiments 295, 296, 297, 299, 300, 305 (a time limit of 15 seconds) and `side/small-136b`.

**290 and 298 are not in 0.2.136:** each failed one condition of its count. The join was built on a stack that held both, and 295 (the brackets) and 296 (`try_cp`, `try_private`, and the same in PowerShell) need them. So both come with this version, as second attempts: experiment 307 for 298, first in line (`dev/drafts/try-home/second.md`), and 304 for 290 (`dev/drafts/secret-brackets/second.md`). If 307 fails, 296 cannot go out as it is; if 304 fails, the part of 295 on round brackets cannot.

## The trial and the count

`python3 dev/drafts/next-version/jobs.py trial|count <v> 7=<commit> 295=<commit> 300=<commit> 297=<commit> [first seed]` puts the jobs of all eight plans behind the usual checks, on a `ci/` branch.

**Who is compared with whom.** Several experiments change the same thing, so the released version is not always the right r. The first trial used it nearly everywhere, and three conditions answered for a neighbour instead of the change they are about. Since then, and before the count:

| Experiment | r | v |
|---|---|---|
| 298, 296, 299 | released 0.2.136 | the join |
| 290 | released 0.2.136 | the join without 295 |
| 295 | the join without 295 | the join |
| 305 | the join with 7 seconds | the join |
| 300 | the join without 300 | the join |
| 297 | the join without 297 and 300 | the join without 300 |

The four other commits are kept on `side/next-arms`. They are made from the join by taking the change back, and anew whenever the plugin of the join changes. No condition and no limit was touched by this.

The plans, probes and judges are on `main` before the count. Then one count, judged once.

Count seeds, none used so far: 295: 8304 to 8306. 296: 7421 to 7423 (large projects) and 7431 to 7433 (Windows without Git Bash). 297: 9701 to 9703. 299: 8991 to 8993. 300: 9711 to 9713. 305: 9721 to 9723. 307: 7441 to 7443. 304: 8331 to 8333.

The phrases for the count of 299 lie sealed in the project's files (`next-version/phrases-count.json`). Nobody who works on the word list opens them. They are put beside `dev/drafts/last-word/probe.py` for the count and not before.

## Texts for the work list

"Done when" stays as it is in every row. `{{...}}` comes from the judges of the counts. Rows 3 and 40 are written by the release of 0.2.136 from the count of 292 and need nothing here, unless that count fails.

- **Row 13**, only after the counts of 291, 297, 300 and 305: put "accepted by the owner" in place of "part done", and end the state with: "Since {{N}} the plugin's own saves stop too when the check gives no answer (experiment 300), and so do file edits of `CLAUDE.local.md` (experiment 297). The check has 15 seconds instead of 7 in Claude Code (experiment 305); Copilot keeps 7, because it waits only 10. **Accepted by the owner on 2026-12-25, as a named limit:** what a shell command writes while the check is broken or too slow goes through unchecked. Stopping it would stop all shell work."
  If 305 fails, its sentence is left out and the row says what the count showed.
- **Row 23**, needs no count: "**accepted by the owner on 2026-12-25, not done.** Experiment 224: no difference shown for rules used in one repo, 48 of 48 in all three arms, 40 stand-in sessions each. The built-in memory was played from its documentation, because its own wording is not public. The comparison with the real one is not made: it would cost about 120 sessions and change nothing for users."
- **Row 41**, only after the counts of 291, 297 and 300: as row 13, without the sentence on 305.
- **Row 50**, only after the count of 292: put "accepted by the owner" in place of "part done", and "**Accepted by the owner on 2026-12-25, as named limits:**" in place of "**Not met:**" in front of the folder reached through a link or a short name and the others named there.
- **Row 70**: "part done", not "done". A line cut out by hand is clean at the end of the turn (24 of 24 made-up cases in bash on Linux, a trial, with `c5c98402`). Three gaps stay, 32 cases of that trial, none worse than in 0.2.136, where all 66 cases kept the value: a whole file deleted or renamed (`working-style`, `conventions`, `about-me`, and topics outside the session), an older copy put back with its old date, and a line cut out while another session holds the lock. Experiment 306 repairs them, in the version after this one. PowerShell was not probed. The changelog and `docs/limits.md` name the gaps.
- **Rows 64, 68, 69** (295), **65, 66, 67** (299) and the numbers that `side/stack-136` gave to later rows (72, 73): their experiments' plans have the text. The numbers are looked up in the released list first.

## Experiment 284 (row 12)

Its plan and its `world.py` name 0.2.135 (`2f6c770c`), and 0.2.136 changes the check for secrets. Before the first session, put the version that is installed then into both: in `E284-old-secrets-in-the-notes.md` the line "**v:**" and the sentence on what the scan names, in `E284-set/world.py` line 4 and `ARMS`. Then run `try.py` again, since the sentence is about what that version's scan names. That is a change before any session, so the plan stays valid. The same holds for 282 and 283, which name the same commit; 283 also has a patch on top that must still apply.

## What cannot be tested here

- A real Copilot chat, Windows 10 and 11, a computer whose administrator limits PowerShell.
- A real session with a model for any part of this version.
- On the owner's Mac: bash 3.2 and the timings at rest, as far as the plans ask for them.
