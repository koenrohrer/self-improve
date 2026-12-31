# Beside experiment 384: is the repair to blame for the failed check on Windows? Written down before it runs

**A diagnosis. It decides nothing about 384**, which stays not passed by condition 8, whatever comes out here. No limit, the patch and the hook's 3 seconds stay as they are.

In the count one of 68 script check jobs failed: `page-edit (windows-2025)`, three checks of "sifted". By reading, the hook stopped looking at its limit and left the last of 25 edits undone.

**What runs.** "sifted" alone, from `dev/test_page_edit.py`, 20 times with the plugin of 01dc9ded (r) and 20 times with `variant.patch` on it (v): 20 jobs on windows-2025, each once with r and once with v,
right after each other. r goes first in the odd jobs, v in the even ones. Every run counts and none is started again; a job that GitHub ends without output is told and left out as a pair.

**What is recorded for each run:** passed or not; how long the whole hook took; how many looks of the secret check were done; when the last look was done, in seconds after the hook's start; the hook's own clock at the last look
(it counts whole seconds and stops at 3, so it can stop up to a second early); how many edits were not reached. For the times both copies write a line to a file at each step, in the same way.

**What is reported:** failures for r and v; for each time the median, the slowest and the difference v minus r within each job. If v is slower, that is told even if all 40 pass.

**What it can't show:** the failed job had run the other checks of that file for minutes before, and this one starts fresh. 20 runs can miss a rare failure.
