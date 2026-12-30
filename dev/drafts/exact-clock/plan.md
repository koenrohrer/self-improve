# Row 161: the last of a long list of pasted edits is done, also on a slow Windows computer

Not run yet. No model. It stays apart from experiment 384, which stays not passed; the runs with its patch only show that this repair holds there too.

**The fault.** The prompt hook looks at pasted edits for 3 seconds, by bash's `SECONDS`. That clock counts whole seconds of the day, so it says 3 anywhere from 2 to 3 seconds after the start. On GitHub's Windows machines the last look for 25 edits begins about 2 seconds after the start.

**The 3 seconds stay.** Claude Code ends the prompt hook after 5 (`hooks.json`), and an ended hook answers nothing: the edits would be neither done nor named. A look at 20 edits that has begun is finished, and what waits still has to be written.

**The change** (`variant.patch`): `edits_late` in `lib/page-edit.sh` asks bash's exact clock, `EPOCHREALTIME`, counted from the start of the script. 6 lines, and one more on an existing line of `si.sh`.
- The hook never looks at edits for longer than 3 seconds, which it could already do before when it began right after a full second. So its longest time does not grow, but for the few hundredths that bash needs to start.
- An edit that is not reached stays open and is named, as before.
- The check for secrets is not touched. No look is left out or cut short.
- With a bash older than 5 the old clock stays: a Mac's own bash 3.2, and older Git Bash. There a list can still be cut short a little after 2 seconds.

**A check that does not depend on the machine** (`test_si.py`): both clocks are set by hand. At 2.1 seconds, with bash's clock at 3, the last edit is still looked at; at 3.1 seconds it is not, and stays open. The first fails without the change.

**Already known.**
- Every script check ran on Mac, Linux and Windows with the change on main at cf159994 (run 52854394303): 67 of 68 jobs passed. The one that failed is docs, by one check: the changelog names 1709 script checks and 1712 ran. That number is set at a release.
- A trial of the probe on two machines (run 52856399028, jobs 101 and 102, which are not among the 20) worked: 8 of 8 runs reached the last edit, 4 of them without the change. Two earlier starts gave no run at all, because the copies had the wrong line ends.

**The run** (`run.yml`, judged by `read.py`). "sifted" from `test_page_edit.py`, 25 edits with two secrets among them, on 20 machines with windows-2025. Each runs four copies of the plugin, one after the other, in an order that turns from job to job: main, main with the change, main with 384's patch, and both patches. That is 40 runs with the change and 40 without. Every run counts. A job that GitHub ends without output is told and run once more, whole.

**Passes when both hold:**
1. All 40 runs with the change reach the last edit and pass the check.
2. In all 40 the hook ends in under 5 seconds.

The runs without the change are reported and decide nothing: it was cut short in 2 of 40 runs before, so 40 runs may well show none. That the change repairs the cause is shown by the check above, not by these runs.

**What follows.** Passed: it goes into the next version, and row 161 is closed. Not passed: it stays out, and the row stays open with the result. It is judged once.

**Not covered:** a list so long that it takes more than 3 real seconds; there the rest stays open and is named, as today. Windows without Git Bash, which can't take pasted edits.
