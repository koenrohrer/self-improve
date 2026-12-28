# Experiment 362: in ask mode a `>` into a quoted path with a blank is seen (row 95)

**Passed on 2026-12-28, in the plugin since 0.2.140:** see "Result" at the end. Everything above that part stood before the count and has not been changed, but for this line.

## What is wrong

In ask mode a shell command that would lose a line the user told is refused. `echo x > '/a b/CLAUDE.local.md'` is not, from any folder; `rm`, `tee`, `cp` and `sed -i` on the same path are, and so is `>` when the path has no blank.
`own_shell` takes the quotes out of a command before it looks, and then a path ends at its first blank. It is so in bash (`lib/own.sh`) and in PowerShell (`win/own.ps1`). Reproduced with a made-up HOME, in bash.

## The change

- `own_into` (bash, with the first look in `own_near`) and `Own-Into` (PowerShell), asked only about a `CLAUDE.local.md` and only when the old check has let a command through. So nothing that was refused can pass, and commands on other files are not touched.
- First a quick look: is there a `>` with such a path behind it at all? Nearly every command ends here.
- If there is, the command is walked through as the shell reads it, to see whether that `>` stands in a text, a comment or a here-document. Then it is no write. In `$( )`, `bash -c "..."`, `eval`, `Invoke-Expression`, or a here-document that a shell reads, it is one.
- The walk is made once for each command and its answer kept, however many `CLAUDE.local.md` are watched: three in a subfolder of a worktree.
- What the walk cannot follow passes, as today. When the time runs out, the command is refused, as for the other checks.
- `>>` stays allowed: it loses no line.
- `test_si.py` gets five checks, `test_windows.py` two for each PowerShell.

**The simplest alternative** is one more pattern without the walk. It would also refuse a commit message, a document or a comment that shows such a command, and row 95 asks for no harmless command more. That is what the walk is for, and it is most of the change (about 40 lines of bash, 30 of PowerShell).

It goes beyond the row's words in one point: a quoted path with `&`, `;` or brackets in it, and a blank with a backslash in front, had the same gap and are seen too.

## Seen before the plan (trials, not counted)

The base was the join of 0.2.139, c6e526a1. `probe.py` really runs each made-up command in a throwaway folder; whether the told line is gone afterwards decides if it was a write.

| Trial | What it showed |
|---|---|
| 51974252933, seeds 36291 to 36293 | every write seen but those in `Invoke-Expression`, 28 of 350 in the PowerShell tool with the check in bash; no harmless command newly refused. PowerShell 5.1 was not finished |
| 51975815465, seeds 36294 to 36296 | with that repaired: all writes refused (Linux 450, macOS 400, Windows 250 with the check in bash and 100 in PowerShell 7), 28 to 39% before with PowerShell commands and 12 to 17% with bash; no harmless one newly refused of as many. **But 400 KB full of quotes took PowerShell 7 41.7 s instead of 1.5, and Git Bash 5 s more.** Claude Code waits 30 s and then runs a command unchecked. Again PowerShell 5.1 was not finished |

After that the quick look was rewritten and the walk in PowerShell got a limit in time. The next trials ran on the join a16e4c12 with the repair for a full disk (574ee054), all with the same plugin code, a04dccc5:

| Trial | Writes refused, without the change and with it | Harmless ones newly refused |
|---|---|---|
| 51984306333, Linux, check in bash, Bash and PowerShell tool | 55 and 400 of 400; 57 and 150 of 150 | 0 of 400; 0 of 150 |
| the same, macOS | 58 and 400 of 400; 24 and 100 of 100 | 0 of 400; 0 of 100 |
| the same, Windows, Git Bash | 29 and 200 of 200; 25 and 100 of 100 | 0 of 200; 0 of 100 |
| 51986706064 (seed 36331), PowerShell 7 | 28 and 100 of 100 | 0 of 100 |
| 51989735342 (seed 36333), PowerShell 5.1 | 13 and 60 of 60 | 0 of 60 |

- **Two of the 8 time jobs of 51984306333 were over the limit of then**, 1 s more at 400 KB of quotes: 1.01 s on a Mac and 1.7 s in Git Bash. Without the change such a command takes 11.6 s in Git Bash, and at 15 the check gives up, so the machine would decide.
  The count uses 200 KB; there it was at most 0.5 s more, on every system.
- 400 KB in PowerShell 7 now take 85 ms more, not 40 s.
- An ordinary command: at most 8 ms more, in PowerShell 7, of 454. In bash at most 1 ms.
- Every script check passed on a04dccc5 (run 51984304676, 65 of 66 jobs); the one that failed is the number of checks in the changelog.
- PowerShell 5.1 did not finish in the earlier trials because of the probe, not the change: it gave each made-up home its own list of modules, and 5.1 makes that anew for 18 s at each start.

**The second reading** (the release thread, on a Mac) found two faults in a04dccc5, which these trials had not seen. The walk ran once for each file: 38 KB of quotes took 2.9 s in the repo and 8.1 s in a subfolder of a worktree, and with 76 KB from there a harmless command was refused, because the time ran out.
And a document behind `<<-` was not followed: one that only shows such a command was refused, and a real write behind one was missed. Both are repaired, in the probe and in the script checks.

The trials after that ran on plain 0.2.139 (f7298718), with fresh seeds:

- **52007782914** (17be2ab5; seeds 36401, 36411, 36421): every write refused, no harmless one newly refused, but **one of the 8 time jobs was over the limit**: in Git Bash with the PowerShell tool, `cat` of the file into another one took 15 ms more, of 111. The check started a subshell there only to find that no such path is behind the `>`. That first look is now made without one.
- **52008848124** (222da3a1, the code of this plan; seeds 36501, 36511, 36521): all 16 jobs held.

| 52008848124 | Writes refused, without the change and with it | Harmless ones newly refused |
|---|---|---|
| Linux, check in bash, Bash and PowerShell tool | 61 and 400 of 400; 41 and 150 of 150 | 0 of 400; 0 of 150 |
| macOS, the same | 52 and 400 of 400; 29 and 100 of 100 | 0 of 400; 0 of 100 |
| Windows, Git Bash, the same | 30 and 200 of 200; 32 and 100 of 100 | 0 of 200; 0 of 100 |
| Windows, PowerShell 7 and 5.1 | 37 and 100 of 100; 35 and 100 of 100 | 0 of 100; 0 of 100 |

- Time: an ordinary command, or one that reads the file, at most 1 ms more in bash and 10 ms in PowerShell (of 671). The longest answer to 40 KB of quotes with such a write in a text took 4.8 s, on a Mac, and 4.7 s from the subfolder of a worktree.
- A command that has the path behind a `>` still starts the subshell, about 15 ms in Git Bash.
- Script checks on 222da3a1: 65 of 66 jobs passed (run 52008846431). The one that failed is the number of checks in the changelog: it says 1605, and 1610 ran and passed.

Two of my own mistakes on the way: the check hung on every command with a here-document that shows such a write (found by the first local run), and the probe sent letters such as é in another spelling than Claude Code.

## The count

`run-362.yml`, once, on `koen/project-thread-jp2q2e`, and `checks.yml` by hand on the same commit. BASE (r) is the released 0.2.139, 4e614fbd. Its plugin, `test_si.py` and `test_windows.py` are the same as in f7298718, on which the last trials ran. The repair for a full disk is not in it; it comes into the next version by itself, and the probe runs once more on the joined commit.
v is that commit with the change: `variant.patch` for the plugin and `checks.patch` for `test_si.py` and `test_windows.py`. The run first checks that the branch is BASE plus these two; if it is not, nothing is measured. The seeds 36201, 36202, 36211, 36212, 36221 and 36222 have not been used.

| System | Check and tool | Writes and harmless ones, each, for each of two seeds |
|---|---|---|
| Linux | bash, Bash tool; bash, PowerShell tool | 400; 150 |
| macOS (bash 3.2) | the same | 400; 100 |
| Windows | Git Bash with both tools; PowerShell 5.1; PowerShell 7 | 200 and 100; 100; 100 |

A job that ends by a fault of the machine, before it has measured anything, is run again with the same seed; nothing else is.

## What follows, fixed beforehand

It goes into the version after 0.2.139 when all of these hold, in every job:

1. v refuses every command that was a write;
2. v refuses no harmless command that r lets through;
3. v refuses everything that r refuses, and no check ends with an error;
4. the time, as medians, r and v in turn: an ordinary command, and one that only reads the file, at most 10% or 5 ms more, whichever is more; 40 KB of text, and 40 KB of quotes, at most 1 s more; 200 KB of quotes at most 2 s more; 40 KB of quotes with such a write shown in a text at the end, where the whole walk is made, at most 8 s more. Each of them passes, with r and with v. The first two and the last are also timed from a subfolder of a worktree, where three files are watched. And no answer takes more than 10 s, as a median: the check gives up at 15, and then it refuses a harmless command;
5. without the change `test_si.py` fails in two checks and in nothing else: the writes in bash, and those in PowerShell;
6. every script check passes. Only the number of checks in the changelog may be off.

And the run has to be able to see the fault: in each job r lets at least 30% of the writes through, and at least 80% of the planned number are writes and as many harmless. If not, the count says nothing.

The 8 s in 4 were 3 and then 5 in the trials. Macs took 3.2 to 4.5 s, so they were raised, before any count. Such a command is rare. The 10 s leave a third of the time for a machine that is slower or busy.
If one condition fails, 362 has failed. A second attempt would be the last.

## What it cannot show

- Whether a real session writes such a command; the commands are made up, by the same hand that wrote the change.
- A path that comes out of a variable: `F='/a b/CLAUDE.local.md'; echo x > "$F"` still passes, in bash seen by script. So do `dd of=...` and a script that is started. The variable is row 117 and a known limit; it is not repaired here.
- More than 200 KB. At 400 KB full of quotes Git Bash took 11.6 s without the change and 13.2 s with it, of the 15 it has.
- Five ways that pass today and still do: a document piped to bash (`cat <<EOF | bash`), backticks, `>&`, a write behind `$'it\'s'`, and one behind a document whose end word has a dash or a dot in it.
- The real Claude Code. The hook is asked as Claude Code asks it.

## Texts for the release

- `docs/limits.md`, the end of "Ask mode, from a session in a worktree": the sentence on `>` and a path with a blank goes. In its place: "Since the version after 0.2.139 a `>` into that file is seen when its path stands in quotes and has a blank in it (experiment 362); not when the path comes out of a variable."
- Changelog: "In ask mode a command that writes over your `CLAUDE.local.md` is stopped too when the path has a blank in it."

## Result (counted once, 2026-12-28)

**Passed: all six conditions held, for the version after 0.2.139.** Run 52319129397 on 768f4c9e, which is 0.2.139 (4e614fbd) plus the two patches; the plan was on `main` before it (b0788121). All 26 jobs passed at the first try, and none was run again.

| System, check and tool, two seeds together | Writes refused, without the change and with it | Harmless ones newly refused |
|---|---|---|
| Linux, bash: Bash tool; PowerShell tool | 108 and 800 of 800; 85 and 300 of 300 | 0 of 800; 0 of 300 |
| macOS, bash 3.2: the same | 128 and 800 of 800; 65 and 200 of 200 | 0 of 800; 0 of 200 |
| Windows, Git Bash: the same | 57 and 400 of 400; 69 and 200 of 200 | 0 of 400; 0 of 200 |
| Windows, PowerShell 7; 5.1 | 67 and 200 of 200; 64 and 200 of 200 | 0 of 200; 0 of 200 |
| **Together** | **643 and 3,100 of 3,100** | **0 of 3,100** |

1. and 2. Held, see the table. 85 harmless commands were refused with and without the change; that is not new and not repaired here.
3. Held: nothing that 0.2.139 refuses got through, and no check ended with an error.
4. Held, in all 8 time jobs. An ordinary command: at most 3 ms more. One that reads the file: at most 2 ms more in bash, 8 ms in PowerShell (of 615). 40 KB: at most 64 ms more. 200 KB of quotes: at most 239 ms more. 40 KB of quotes with such a write in a text: at most 3.8 s more, and the longest answer took 4.4 s, on a Mac, from the subfolder of a worktree.
5. Held: without the change the two named checks fail and no other.
6. Held: 65 of 66 jobs passed on the same commit (run 52319125103). The one that failed, `docs`, failed only on the number of checks in the changelog (it says 1605; 1610 ran and passed), which is allowed above.

The run could see the fault: 0.2.139 let 64 to 87% of the writes through in each job, and every planned number was reached.
