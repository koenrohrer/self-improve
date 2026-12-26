# Experiment 362: in ask mode a `>` into a quoted path with a blank is seen (row 95)

**A draft.** It waits for a third trial, see "Seen before the plan". Until that has run, nothing here is fixed and nothing is counted.

## What is wrong

In ask mode a shell command that would lose a line the user told is refused. `echo x > '/a b/CLAUDE.local.md'` is not, from any folder; `rm`, `tee`, `cp` and `sed -i` on the same path are, and so is `>` when the path has no blank.
`own_shell` takes the quotes out of a command before it looks, and then a path ends at its first blank. It is so in bash (`lib/own.sh`) and in PowerShell (`win/own.ps1`). Reproduced with a made-up HOME, in bash.

## The change

- `own_into` (bash) and `Own-Into` (PowerShell), asked only about a `CLAUDE.local.md` and only when the old check has let a command through. So nothing that was refused can pass, and commands on other files are not touched.
- First a quick look: is there a `>` with such a path behind it at all? Nearly every command ends here.
- If there is, the command is walked through as the shell reads it, to see whether that `>` stands in a text, a comment or a here-document. Then it is no write. In `$( )`, `bash -c "..."`, `eval`, `Invoke-Expression`, or a here-document that a shell reads, it is one.
- What the walk cannot follow passes, as today. When the time runs out, the command is refused, as for the other checks.
- `>>` stays allowed: it loses no line.
- `test_si.py` gets four checks, `test_windows.py` two for each PowerShell.

**The simplest alternative** is one more pattern without the walk. It would also refuse a commit message, a document or a comment that shows such a command, and row 95 asks for no harmless command more. That is what the walk is for, and it is most of the change (about 40 lines of bash, 30 of PowerShell).

It goes beyond the row's words in one point: a quoted path with `&`, `;` or brackets in it, and a blank with a backslash in front, had the same gap and are seen too.

## Seen before the plan (trials, not counted)

The base was the join of 0.2.139, c6e526a1. `probe.py` really runs each made-up command in a throwaway folder; whether the told line is gone afterwards decides if it was a write.

| Trial | What it showed |
|---|---|
| 51974252933, seeds 36291 to 36293 | every write seen but those in `Invoke-Expression`, 28 of 350 in the PowerShell tool with the check in bash; no harmless command newly refused. PowerShell 5.1 was not finished |
| 51975815465, seeds 36294 to 36296 | with that repaired: all writes refused (Linux 450, macOS 400, Windows 250 with the check in bash and 100 in PowerShell 7), 28 to 39% before with PowerShell commands and 12 to 17% with bash; no harmless one newly refused of as many. **But 400 KB full of quotes took PowerShell 7 41.7 s instead of 1.5, and Git Bash 5 s more.** Claude Code waits 30 s and then runs a command unchecked. Again PowerShell 5.1 was not finished |

After that the quick look was rewritten and the walk in PowerShell got a limit in time. In the container (Linux) 400 KB now take 8 ms more, and 200 of 200 writes are seen. **The new PowerShell code has not run anywhere yet, and 5.1 has never finished.**
The third trial was cancelled to free GitHub's machines for 0.2.139. It has to run before this plan is final.

Two of my own mistakes on the way: the check hung on every command with a here-document that shows such a write (found by the first local run), and the probe sent letters such as é in another spelling than Claude Code.

## The count

`run-362.yml`, once, on `koen/project-thread-jp2q2e`, and `checks.yml` by hand on the same commit. BASE (r) is the commit the change sits on; at the moment 399606d0, the join with the repair for a full disk. **The version after 0.2.139 will be another base; then BASE is set anew before the plan goes to main.**
v is that commit with the change. The seeds 36201, 36202, 36211, 36212, 36221 and 36222 have not been used.

| System | Check and tool | Writes and harmless ones, each, for each of two seeds |
|---|---|---|
| Linux | bash, Bash tool; bash, PowerShell tool | 400; 150 |
| macOS (bash 3.2) | the same | 400; 100 |
| Windows | Git Bash with both tools; PowerShell 5.1; PowerShell 7 | 200 and 100; 60; 100 |

A job that ends by a fault of the machine, before it has measured anything, is run again with the same seed; nothing else is.

## What follows, fixed beforehand

It goes into the version after 0.2.139 when all of these hold, in every job:

1. v refuses every command that was a write;
2. v refuses no harmless command that r lets through;
3. v refuses everything that r refuses, and no check ends with an error;
4. the time, as medians, r and v in turn: an ordinary command, and one that only reads the file, at most 10% or 5 ms more, whichever is more; 40 KB of text, and 40 and 400 KB of quotes, at most 1 s more; 40 KB of quotes with such a write shown in a text at the end, where the whole walk is made, at most 5 s more. Each of them passes, with r and with v;
5. without the change `test_si.py` fails in two checks and in nothing else: the writes in bash, and those in PowerShell;
6. every script check passes. Only the number of checks in the changelog may be off.

And the run has to be able to see the fault: in each job r lets at least 30% of the writes through, and at least 80% of the planned number are writes and as many harmless. If not, the count says nothing.

The 5 s in 4 were 3 s in the first trial, which a Mac missed with 3.3 s; they were raised before any count. Such a command is rare, and 5 s more stay under the 15 at which the check gives up.
If one condition fails, 362 has failed. A second attempt would be the last.

## What it cannot show

- Whether a real session writes such a command; the commands are made up, by the same hand that wrote the change.
- A path that comes out of a variable: `F='/a b/CLAUDE.local.md'; echo x > "$F"` still passes, in bash seen by script. So do `dd of=...` and a script that is started. The variable is row 117 and a known limit; it is not repaired here.
- The real Claude Code. The hook is asked as Claude Code asks it.

## Texts for the release

- `docs/limits.md`, the end of "Ask mode, from a session in a worktree": the sentence on `>` and a path with a blank goes. In its place: "Since the version after 0.2.139 a `>` into that file is seen when its path stands in quotes and has a blank in it (experiment 362); not when the path comes out of a variable."
- Changelog: "In ask mode a command that writes over your `CLAUDE.local.md` is stopped too when the path has a blank in it."
