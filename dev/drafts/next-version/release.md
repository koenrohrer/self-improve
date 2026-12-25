# Text for the changelog

For the version after 0.2.136. `{{N}}` is its number. `{{MAC}}` comes from the timing on the Mac, `{{CHECKS}}` and `{{CHECKS32}}` from the script checks on the release commit. If the timing does not hold, the part on round brackets is taken out, with its change.

## {{N}}
Six changes in one version. Four are about the check for secrets, two about trying a new skill.

- A password in round brackets, `password: (...)`, is no longer saved.
- When the check for secrets gives no answer, the plugin saves nothing, and `undo` asks it first.
- That check also counts as failed when it ended without having looked, and `CLAUDE.local.md` is protected then too.
- On a busy computer fewer harmless texts are refused as too long.
- Trying a new skill never copies your `~/.claude` folder.
- A new skill is also tried in a project of over 500 MB, and on Windows without Git Bash.

### A password in round brackets is stopped, and one you take out is gone from the copies
- **What was wrong.** `password: (a generated password)` was taken for a remark and saved. And after you took a secret out of a note by hand, the plugin's own copies beside the note could keep it until the next session or longer.
- **Now** it is refused when it stands right behind ":", "=" or "is", and the copies follow at the end of the turn in which the note was changed. `log.md` and `history.md` are the record of changes and do not; the check names the lines there.
- **The evidence.** Experiment 304, by script on Windows Server 2025, Ubuntu 26.04 and macOS 15: of 102 such lines none was stopped before and at least 99 now; 0 of 1,584 harmless remarks are refused; of 360 values taken out none was in a copy that the check does not name. On the owner's Mac at rest: {{MAC}}.
- **Not covered.** `password (...)`, `password - (...)`, two brackets, words behind the value in the bracket, and words and a number such as "(Summer2026)". A value can stay in `track.tsv` when you delete or rename a whole notes file, put back an older copy, or another session is saving at that moment.
- **New, and not wanted.** A checksum in round brackets behind the name of a secret, `token (sha256) = (<checksum>)`, is refused.

### When the check for secrets gives no answer, nothing is saved
- **What was.** Since 0.2.136 Claude cannot edit your notes files then. But a check that was empty or cut short ended without an error and did not count as failed, the plugin's own saves went through with it, and `undo` never asked the check.
- **Now** the check has to say that it got to its end. If it does not, edits of your notes files and of a repo's `CLAUDE.local.md` are stopped, and so are the plugin's own saves: a note, `undo`, edits from the notes page, an import, a save from another app. `undo` no longer brings back a line the check refuses.
- **What you may notice.** As long as the check is broken, Claude cannot edit these files, your own text in `CLAUDE.local.md` included. `/self-improve:doctor` finds the cause, and what it says about this is up to date again.
- **The evidence.** Experiment 297, in the real Claude Code with a stand-in for the model: 1,098 of 1,098 edits in the notes folders and 324 of 324 of a `CLAUDE.local.md` stopped, and all 2,016 other writes as before. Experiment 300, by script: with the check cut short at random places none of 720 harmless texts and none of 1,032 with a key was saved; `undo` brought back a key in 72 of 72 cases before, in 0 now.
- **Not covered, on purpose.** What a shell command writes still goes through then, also into your notes; stopping it would stop all shell work. So do your skills, the plugin's log, Claude Code's own memory, and everything in Claude Code before 2.1.295.

### The check for secrets may take 15 seconds, not 7
- **What was wrong.** On a busy computer harmless texts were refused as too long.
- **Now** the check looks for up to 15 seconds; Claude Code waits 30. For Copilot it stays at 7, because Copilot waits only 10.
- **The evidence.** Experiment 305, on GitHub's machines kept busy on purpose: 65 of 108 harmless texts were refused before, 10 now, all on Windows under the heaviest load. No text with a key went through. The slowest answer took 21 seconds.
- **The price.** A text that really is too long is refused after 15 seconds, not after 7.

### Trying a new skill never copies your `~/.claude`
- **What was wrong.** A new skill is tried in a throwaway copy of the folder the session runs in. When that folder held your home folder, or was `~/.claude` itself, or in Git Bash had a link to it, the copy took `~/.claude` in.
- **Now** no copy is made there; the skill is kept untried and you are told why.
- **The evidence.** Experiment 307, by script on the same three systems: a marked file was copied in 156 of 189 cases before, in 0 now, and the skill was still tried in 96 of 96 other folders.

### A new skill is also tried in a large project, and on Windows without Git Bash
- **Now** a project of over 500 MB is tried too, and Windows without Git Bash tries plain commands.
- **The evidence.** Experiment 296, by script on the same three systems: 20 of 20 made-up broken skills were caught on every machine, 0 of 540 good ones refused, and none of 1,134 forbidden steps was run.
- **Not covered.** Where the copy cannot hold the whole project, as in Git Bash, 156 of 240 broken ones were caught, 65%. Over 200,000 files, or when the copy takes over 60 seconds, a skill stays untried. The trial still refuses right skills when their words differ from what was run (experiment 311); that repair comes in the next version.

### Checks, tries, and what did not make it
- Script checks: {{CHECKS32}} with bash 3.2; {{CHECKS}} with a newer bash.
- **One count for all.** Eight changes were counted in one run, on one copy. What goes out is that copy without 295 and 299. The script checks and the probes of the six ran once more on it, with other numbers; that checks the join and is no second count.
- **Experiments 295 and 299 are not released:** a key behind a path, and hearing every "no" in ask mode. Both did better than 0.2.136 and not well enough. Their second tries come later.
- **Slower:** without Git Bash the end of each turn on Windows takes 0.14 to 0.19 seconds longer. It runs in the background. When you changed a note by hand, the end of that turn took up to 0.6 seconds longer.
- **Not tried:** a real model with any part of this version, a real Copilot chat, Windows 10 and 11, and a computer whose administrator limits PowerShell.
