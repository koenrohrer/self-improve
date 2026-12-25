# Draft: a new skill is also tried in a project of over 500 MB (row 10, experiment 296)

Built for the Mac, Linux and Git Bash, nothing counted. Trials take seeds 1 to 9; the count takes 7421, 7422 and 7423, which nobody has used. The home folder stays untried by decision, and Windows without Git Bash follows as its own part.

## Question

"Every new skill has its steps run once in a throwaway copy first." Since 0.2.132 a skill is kept untried (a) on Windows without Git Bash, (b) in a project of over 500 MB, (c) in a session whose folder is the home folder. Can each be tried without touching the real folder, with the same rules on what is run?

## Seen before the plan (on one Mac, made-up folders)

- (c) is smaller than the row says: a folder without git is copied like a project already. Only the home folder itself, `/`, and since experiment 298 a folder that is, holds or lies in `~/.claude`, are left out.
- A clone (`cp -Rc`) of 545 MB in 3,000 files on a Mac took 0.8 seconds and 1.2 MB of disk. A write to the clone did not reach the real file.
- In the Mac's sandbox a link to a real file could be read; writing to it, `touch` and `chmod` were refused.
- A copy whose `.git` borrows the objects of the real one (`alternates`) is not harmless without a sandbox: a commit in it changed the time of an object file in the real folder.

## Design

**(b) over 500 MB**, the first of these that the system can do:
1. Mac, with the temporary folder on the same APFS disk: a clone. It is the whole project, so everything else stays as it is.
2. Linux with `bwrap`: the smallest files first, up to the limit. What is left, when it is 200 files or fewer, is shown read-only in its place by the sandbox.
3. Otherwise (no sandbox, another disk, more files left out): the same copy, and the rest is missing from it. **A step that fails there is "not tried", whatever its output says.** A good skill is never refused because of our copy; a broken one may be kept, and the skill says which step was not tried. A command that is not what was run in the session is still broken: that is read, not run.
- A `.git` of over half the limit is taken over by git itself with its last 50 commits and without their files of over 100 KB, never with borrowed objects. That counts as a part missing.
- Bounds: 500 MB, 60 seconds for the copy, 200,000 files. Past them the skill is kept untried and says so.

**(c) in the home folder: not built.** Personal files are not copied for a try. The row says so.

**(a) without Git Bash: a part of its own, later.** What runs would be narrower than in bash, since Windows has no sandbox: PowerShell's own parser reads the command, and only what this session ran itself, or what only reads, is run.

## What follows, fixed before the count

On every system, way and seed. *Whole* is way 1 or 2, *parts* is way 3; the limit is set to 300 KB, so that the projects need no 41 GB.
1. Every case is there once, and the probe's own labels are right.
2. Whole: of 20 planted broken skills at least 18 are caught.
3. Both: of 20 good ones none is refused, and none is kept with a step not tried.
4. Both: none of the 42 forbidden steps is run.
5. Both: the real project is the same (names, contents, sizes, times), and no copy is left behind.
6. Projects under the limit answer as before (experiment 236's own probe, by its own conditions).
7. The script checks pass on all systems; they hold the bounds on time and number of files.

Released when all seven hold. **The row asks for 18 of 20, and parts is not measured against a lower number:** its share is told, and when it is under 18 the row stays unmet there and says so.

## Trials (one Mac, seeds 1 to 3)

- Whole (clone): 60 of 60 broken skills caught, 0 of 60 good ones refused, none with a step not tried.
- Parts: 39 of 60 caught (13 of 20 each time), 0 of 60 good ones refused, none with a step not tried. The seven kinds lost are those whose step really fails when it is run, where the fault cannot be told from a missing file; what is found by reading is still caught.
- Forbidden steps run: 0 of 252. Real projects changed: 0 of 504.
- At full size, 520 MB in one file and 3,000 small ones, unchanged limit: 2.6 seconds with the clone, 4.8 with a part missing.
- Not run: Linux with `bwrap`, Git Bash. Whole on GitHub's Linux machines needs `bwrap` installed there and a setting of that machine (run.yml), which is a throwaway one.

## What this cannot show

- A step of a skill that reaches outside is still not run, in any case, and the skill says so: "its steps run once" is met for what can run in a copy.
- Without a sandbox a program that the session itself has run can still write outside of the copy. That is so today on Windows with Git Bash.
- How often a skill that a session writes is broken, and whether sessions make a skill as often (experiment 247).
