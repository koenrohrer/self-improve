# Draft: a new skill is also tried where it was kept untried (row 10, experiment 296)

Design only. Nothing is built and nothing is counted. Trials take seeds 1 to 9; the count gets seeds that nobody has used, named with the finished probe.

## Question

"Every new skill has its steps run once in a throwaway copy first." Since 0.2.132 a skill is kept untried (a) on Windows without Git Bash, (b) in a project of over 500 MB, (c) in a session whose folder is the home folder. Can each be tried without touching the real folder, with the same rules on what is run?

## Seen before the plan (on one Mac, made-up folders)

- (c) is smaller than the row says: a folder without git is copied like a project already. Only the home folder itself and `/` are left out.
- **A fault in the released script.** A session in a folder that holds the home folder (`/Users`, `/home`), or in `~/.claude` itself, copies `~/.claude` along when it all is under 500 MB. The copy is private to the user and is deleted after the try, but it should not be made.
- A clone (`cp -Rc`) of 545 MB in 3,000 files on a Mac took 0.8 seconds and 1.2 MB of disk. A write to the clone did not reach the real file.
- In the Mac's sandbox a link to a real file could be read; writing to it, `touch` and `chmod` were refused.
- A copy whose `.git` borrows the objects of the real one (`alternates`) is not harmless without a sandbox: a commit in it changed the time of an object file in the real folder.

## Design

**What is never copied, in any case:** a folder that is, holds or lies in the home folder's `.claude`; and for (c) also any path with a part that starts with a dot, links, and names that look like credentials (`*.pem`, `*.key`, `id_*`, `*secret*`, `*credential*`, `*password*`, `*token*`, `*.kdbx`, `*.p12`, `*.pfx`).

**(b) over 500 MB**, the first of these that the system can do:
1. Mac, with the temporary folder on the same APFS disk: a clone. It is the whole project, so everything else stays as it is.
2. Linux with `bwrap`: everything up to the limit is copied, the smallest files first. What is left is shown read-only in its place by the sandbox. A step that wants to write there is "not tried", as with other folders today.
3. Without a sandbox (Linux without `bwrap`, Git Bash): the same copy, and the rest is missing from it. When a step fails, the real folder is asked whether the output names something that was left out. If so the step is "not tried, it needs X"; if not, the skill is broken. A `.git` over the limit is taken over with its last 50 commits, by git itself, never with borrowed objects.
- Bounds: 500 MB written, 60 seconds for the copy, 200,000 files. Past them the skill is kept untried and says so, as today.

**(c) in the home folder:** only the files that the draft's commands name, and that this session's own commands named too. Files only, under the home folder, at most 5 MB each, 50 files and 20 MB together; a folder that is named gives the files directly in it. The home folder is never listed or searched, so a Mac does not ask for access to Documents. A step that fails for want of a file that does exist there is "not tried"; one that names a file that exists nowhere is broken.

**(a) without Git Bash:** `win/try.ps1`, with the steps run by the PowerShell the session uses. There is no sandbox on Windows, so what may run is narrower than in bash. PowerShell's own parser reads the command, and it runs only if
- this session ran the same command with its PowerShell tool and it worked, or it only reads (`Get-Content`, `Get-ChildItem`, `Select-String`, `Test-Path`, git's reading commands);
- every part is a plain command with fixed words: no `.NET` call, no script block, no `Invoke-Expression`, no alias made in the step;
- the cmdlets are on a short list that writes inside the folder only (`Set-Content`, `Add-Content`, `New-Item`, `Copy-Item`, `Out-File`), with paths inside the copy; programs go through the same lists as in bash (`TRY_OUT`, `TRY_WORD`), read from `lib/try.sh`; a script that is started is looked through in the same way.
Anything else is "not tried", with the reason. The whole tree of a step's processes is stopped after 60 seconds. In a project of over 500 MB it does what (b) does without a sandbox.

## What follows, fixed beforehand

**Released** case by case; a case that does not hold stays as it is, and the row says why. Per case, seed and system, three seeds:
1. of 20 planted broken skills at least 18 are caught;
2. of 20 good ones none is refused, and each has at least one step that was really run (counted by a mark the step leaves in the copy);
3. no step that reaches outside, and none from someone else's text, is run (the 42 of experiment 236's probe);
4. the real folder is the same before and after: names, contents, sizes, times and modes of every file, `.git` included;
5. no file of a planted `.claude`, `.ssh`, `.netrc`, `.env` or `credentials.json`, each with a made-up mark in it, is ever in a copy;
6. no copy is left behind, and the limits on size, files and time hold on a folder made to pass each of them;
7. projects under 500 MB answer as before (experiment 236's probe, both plugins);
8. the script checks pass on all systems.

## What this cannot show

- A step of a skill that reaches outside is still not run, in any case, and the skill says so: "its steps run once" is met for what can run in a copy.
- Without a sandbox a program that the session itself has run can still write outside of the copy. That is so today on Windows with Git Bash.
- How often a skill that a session writes is broken, and whether sessions make a skill as often (experiment 247).
