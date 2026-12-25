# Texts for the release, if experiment 326 passes

The numbers marked with N come from the deciding run.

**Changelog.** The check for secrets is faster on text full of quotes, such as a skill with a lot of JSON in it: 250 KB took N seconds before and N now
on GitHub's Windows machines, N and N on its Macs. The answers are the same for 12,000 made-up texts and all checks (experiment 326). A trial of a new skill that is
cut off now says so, with its code; once, on Windows, nothing at all had come back, and why is not known: 1,073 repeats all answered.

**docs/limits.md**, behind the paragraph on how the steps of a new skill are tried: "A trial that is cut off says so and keeps nothing (since 0.2.N). Once, on one of GitHub's Windows
machines, a trial had ended without a word; the cause was not found."

**dev/IMPROVEMENTS.md.** Row 74: **done**, with the times. Row 75: stays **open**, because its cause is not known; it says what is repaired.

**Exit codes of `si.sh try-skill`.** The trial itself may end with 0, 1 or 2 and no other: `mode_try_whole` in `lib/try.sh` adds 40 to it inside and takes everything else for a trial
that was cut off. A new code has to be added to the pattern `4[0-2]` there.

**The folder that stays behind (row 85).** Changelog: "On Windows with Git Bash, a trial of a new skill that took too long could leave its throwaway folder in the temp folder, with a part of your project
in it: 9 of 132 tries with 0.2.137, N of 300 now (experiment 326)." docs/limits.md: the paragraph "A trial that is given up can leave a folder behind" goes. Row 85: done.
