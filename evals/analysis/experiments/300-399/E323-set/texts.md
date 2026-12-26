# Texts for the release. The owner chose "Only with a sandbox", and experiment 323 passed: use the first part and the last one. The part "If steps go on running without a sandbox" no longer applies

## If steps are run only in a sandbox (the plan as it stands)

**Changelog.**

### The steps of a new skill are tried only where a sandbox holds them
- **What was wrong.** Since 0.2.132 the steps of a new skill are run once in a copy of your project. In a project with a linked git worktree inside it, such as `.claude/worktrees/x`, a commit tried in the copy landed on your **real** branch, and nothing said so. A link that git brings back, or a script that reads the project's whole path, could do the same. Seen on Linux without `bwrap` and on Windows. On a Mac the sandbox stopped the steps; only some git settings could be written, where `.git` or its `config` is a link.
- **Now** no step is run where there is no working sandbox: on Windows, and on Linux without `bwrap`. The skill is kept and says that its steps were not tried. On a Mac, and on Linux with `bwrap`, steps are tried as before, and the script's own git runs in the sandbox too.
- **What you lose.** On Windows, and on Linux without `bwrap`, a new skill with a broken step is no longer caught, as before 0.2.132.
- **Was your project touched?** Only what a skill's own steps do can be there, such as a commit. `git log` in each worktree and submodule shows commits; `git status` shows changed files.
- **The evidence.** Experiment 323, by script on GitHub's machines: 0 of 240 trials changed the real project, 36 of 240 before, all of them without a sandbox. With a sandbox 20 of 20 broken skills were caught each time and no good one was refused. The Mac's part was run a second time, because the test script had broken off there before it tried a skill. Two earlier repairs that still ran steps without a sandbox were broken by hand and dropped.
- **Not covered.** A sandbox does not keep a step from reading. A `bwrap` that hangs holds the trial up for about 40 seconds. No real project and no work laptop was tested.

**docs/limits.md.** Take out the known fault ("The trial of a new skill can write into your real project"), or shorten it to: "**The trial of a new skill could write into your real project (0.2.132 to 0.2.137, repaired in 0.2.N, experiment 323).** On Windows, and on Linux without `bwrap`, a step such as a commit could land on your real branch when the project holds a linked worktree, a submodule or a `.git` file with a whole path. `git log` in the worktree shows it. The repair does not undo what was written."

In the paragraph "The steps of a new skill are tried once in a throwaway copy":
- From "On a Mac, and on Linux with a `bwrap` that works" to "has run the same command itself before.": "On a Mac, and on Linux with a `bwrap` that works, the system keeps the steps in the copy. Everywhere else no step is run (since 0.2.N, experiment 323): on Windows, on Linux without `bwrap`, and where the system does not let `bwrap` make a sandbox, as on Ubuntu since 24.04 without a profile for it. The skill is kept then and says that its steps were not tried, so a broken one is not caught there."
- "On Linux the first answer after such a try says so" stays.
- Take out, because nothing is copied or run there any more: "Without either, as on Windows with Git Bash, the large files are missing from the copy" up to "(84 of 240)."; "On Windows without Git Bash PowerShell tries the steps" up to "and the skill says so."; and "In Git Bash a project with a link that leads out of it is copied without any of its links."

"A trial that is given up can leave a folder behind, on Windows with Git Bash": say that it is from 0.2.137 or before, since nothing is copied there now. A folder left by an older version still goes when the next new skill comes a day or more later.

"The trial does not look at what git itself starts": take out "Without a sandbox (Git Bash on Windows, Linux without `bwrap`) such a program can reach the network." Row 82 then concerns only what runs inside the sandbox.

**docs/reference.md**, at skill-upkeep: "Before it is kept, a script runs its steps once in a throwaway copy of the project, on a Mac and on Linux with `bwrap`; elsewhere no step is run, and the skill says so (0.2.N)."

**plugin/skills/skill-upkeep/SKILL.md** needs no change: it tells Claude to do what the script answers, and that the skill says which steps were not tried.

**dev/IMPROVEMENTS.md**, row 82 (git starts what the project's settings name): its harm was shown only without a sandbox, and no step runs there any more. Inside the sandbox such a program reaches neither the network nor another folder. Proposed: close it with 323, with no experiment 324, and leave the sentence on it in the limits. If steps go on running without a sandbox, the row stays open and 324 is needed.

## If steps go on running without a sandbox

Nothing is repaired by that answer alone. It needs the third round of the second repair and a plan of its own (see `plan.md`). Until that is released:

**Changelog**, for the small part that is right with either answer: "On a Mac, and on Linux with `bwrap`, the script's own git now runs in the sandbox, a `bwrap` that holds nothing counts as none, and links that lead out are taken away before a step that is done by hand. The known fault on Windows and on Linux without `bwrap` is still there: see the known limits."

**docs/limits.md**, the known fault stays, with this in place of its last two sentences: "The same happens where there is no sandbox when git puts back a link that leads out of the project, when a tool reads the project's whole path from a file and writes there, when a folder of the project stands in your `PATH`, such as an active virtual environment, and when the first line of a tool names the project's real interpreter. Repairs for the first of these were built and not released, because each was broken by another form. What helps today: on Linux, install `bubblewrap`; on Windows there is no switch for the trial alone."

## For either answer

**dev/IMPROVEMENTS.md**, row 83: done with the version, or open with the reason.

**evals/data/results.json** (then `evals/build.py`, which does not run where matplotlib is missing):

```json
"E323": {
 "question": "does the trial of a new skill leave the real project alone when no step is run without a sandbox",
 "sessions": 0, "turns": 0, "plugin": "0.2.137",
 "trials_that_changed_the_real_project": {"with": 0, "before": 36, "of": 240},
 "broken_skills_caught_with_a_sandbox": {"fewest": 20, "of": 20},
 "good_skills_refused": {"count": 0},
 "decision": "passed, for 0.2.138; the Mac's part in a second run, because the probe had broken off there"
}
```
