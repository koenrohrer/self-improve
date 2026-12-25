# Texts for the release, if experiment 319 passes

**Changelog.** Two gaps in the secret guard are closed (experiment 319). A line `# secret_guard: off`, commented out, no longer switches it off, and neither does an `off` that a later line takes back; if you
wrote `OFF` or put a blank before the colon, write `secret_guard: off`, or the guard is on again. A password with a typed backslash and an n, r or t in it is found in file edits and saved notes.
From the audit of every source and test file: a repeated request is remembered although a skill's description holds its verb inside another word ("ship" in "relationship"); a repo that switches Claude Code's own
memory back on is no longer reported as off; `repo-on` says when a folder above still keeps saving off; the import names the right file when Codex or Copilot keep theirs elsewhere; look back keeps Windows paths as they
were typed; `--speed` is right on a Mac; without Git Bash the notes page shows the topics in `self-improve/notes` and reads `- cap: 40`. With `company_update: on` a subagent gets the same caution about the team's notes as the session.

The number of script checks: 1538 with a newer bash on Linux. The number for bash 3.2 is in the log of the Mac's job.

**docs/limits.md**, behind the paragraph on shell commands and the guard: "**A password with `\n`, `\r` or `\t` typed in it (since 0.2.N, experiment 319)** is found in file edits and saved notes. It is not found in a note
that a shell command writes, because there the two signs are a line end, nor when the pair is followed by another backslash or stands right behind '=' or ':'. A text of 200 KB in which every line holds a Windows path takes
about 1.5 s to check, before it was 0.3."

**The reference**, at the settings: the value is `off` in small letters; a line behind a `#` does not count.

**dev/IMPROVEMENTS.md.** Row 81: the plugin's bugs and lines are done, with the version. Left out of it: `lib/try.sh` (the bug 03-hooks-4-001 and four cuts), and cuts in the guard's PowerShell files that the probes of 300, 304 and 305 load.
