# Texts for the release. Experiment 319 passed

**Changelog.** Two gaps in the secret guard are closed (experiment 319). A line `# secret_guard: off`, commented out, no longer switches it off, and neither does an `off` that a later line takes back; if you
wrote `OFF` or put a blank before the colon, write `secret_guard: off`, or the guard is on again. A password with a typed backslash and an n, r or t in it is found in file edits and saved notes.
From the audit of every source and test file: a repeated request is remembered although a skill's description holds its verb inside another word ("ship" in "relationship"); a repo that switches Claude Code's own
memory back on is no longer reported as off; `repo-on` says when a folder above still keeps saving off; the import names the right file when Codex or Copilot keep theirs elsewhere; look back keeps Windows paths as they
were typed; `--speed` is right on a Mac; without Git Bash the notes page shows the topics in `self-improve/notes` and reads `- cap: 40`. With `company_update: on` a subagent gets the same caution about the team's notes as the session.

The number of script checks: 1539 on GitHub's Linux, before the join with the other parts; count again after it. The number for bash 3.2 is in the log of the Mac's job.

**docs/limits.md**, behind the paragraph on shell commands and the guard: "**A password with `\n`, `\r` or `\t` typed in it (since 0.2.N, experiment 319)** is found in file edits and saved notes. It is not found in a note
that a shell command writes, because there the two signs are a line end, nor when the pair is followed by another backslash or stands right behind '=' or ':'. Such texts take longer
to check. 200 KB with a Windows path in every line took 1.5 s on Linux, before it was 0.3, and 1.1 to 1.6 s on a Mac with its bash 3.2; LaTeX there 1.5 to 4.0 s, one long line of such pairs 1.4 to 8.0 s, and
nothing but `\n` 2.4 to 9.4 s (a Mac that was not quite at rest). Claude Code gives the check 15 s, but the plugin's own saves stop after 7 s: a text like the last two can be refused there as too long to check.
At 20 KB the slowest took 0.55 s."

**The reference**, at the settings: the value is `off` in small letters; a line behind a `#` does not count.

**dev/IMPROVEMENTS.md.** Row 81: the plugin's bugs and lines are done, with the version. Left out of it: `lib/try.sh` (the bug 03-hooks-4-001 and four cuts), and cuts in the guard's PowerShell files that the probes of 300, 304 and 305 load.

**evals/data/results.json**, under the experiments; it needs `evals/build.py` afterwards, which does not run where matplotlib is missing:

```json
"E319": {
 "question": "are the secret guard's two gaps closed, with nothing harmless refused and no time lost",
 "sessions": 0, "turns": 0, "plugin": "0.2.137",
 "passwords_with_a_typed_pair_refused": {"with": 180, "before": 125, "of": 180},
 "settings_files_read_right": {"with": 14, "before": 9, "of": 14},
 "harmless_lines_newly_refused": {"count": 0, "of": 720},
 "decision": "passed, for 0.2.138"
}
```

**The one-line record, for the roadmap and the analysis notes.** Experiment 319: two gaps in the secret guard closed, a commented-out "off" and a password with a typed `\n`; by script 180 of 180 such passwords refused instead of 125, 0 of 720 harmless lines newly refused; passed, for 0.2.138.
