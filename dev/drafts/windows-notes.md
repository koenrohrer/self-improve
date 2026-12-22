# Windows without Git Bash: what the documentation says, what was seen, what is open

Read and tried on 2026-12-21, with Claude Code 2.1.354. Pages: `https://code.claude.com/docs/en/<page>`.

## What the documentation says

| What | Page |
|---|---|
| Git for Windows is optional. Without Git Bash the PowerShell tool is on by itself | setup; tools-reference, "PowerShell tool" |
| A command hook without `shell` runs in Git Bash on Windows, and in PowerShell when Git Bash is not installed. `"shell": "powershell"` is PowerShell everywhere. `shell` counts for nothing when `args` is set | hooks, "Command hook fields" |
| `pwsh.exe` (7) is taken if it is there, else `powershell.exe` (5.1) | tools-reference, "PowerShell tool" |
| In a PowerShell hook `${CLAUDE_PLUGIN_ROOT}` is turned into `${env:CLAUDE_PLUGIN_ROOT}`; it works in double quotes and not in single ones | hooks, "Reference scripts by path in PowerShell hooks" |
| Claude Code starts PowerShell with `-ExecutionPolicy Bypass`, for that process only. A policy set by an administrator still wins | tools-reference, "PowerShell tool" |
| Without Git Bash a `PreToolUse` hook that fails blocks the call, unless `onFailure` is set. The plugin sets `"onFailure": "continue"` | hooks, "Failed hooks on Windows without Git Bash" |
| An injected command (`` !`...` ``) in a skill runs in PowerShell there, and a skill with `shell: bash` fails. The plugin's skills have neither | skills, "How injected commands run" |
| There is no field that limits a hook to one system | hooks |

## What it leaves open

- In which encoding a PowerShell hook gets its input and hands back its output.
- What `"shell": "powershell"` does on a Mac or on Linux without PowerShell.
- Whether the path in an `if` filter minds capitals.
- Constrained Language Mode, AppLocker, and a policy that wants signed scripts.

## What was seen on GitHub's Windows Server 2025

The real app, with a stand-in for the model's server on the same machine: no account, no model. Git Bash was renamed away. `dev/test_windows_app.py` repeats the parts that matter.

- The hooks of 0.2.122 do not run there: PowerShell cannot read their bash text, so there are no rules at the start and **no secret guard**. `docs/limits.md` says that the fixed reminder still comes; it does not, because it stands in the same text.
- A hook is started as `pwsh.exe -NoProfile -NonInteractive -ExecutionPolicy Bypass -Command "<text>"`.
- Input and output: the console's encoding there is an old code page (437), so accents break in `[Console]::In` and `[Console]::Out`. Read and written as UTF-8 bytes they hold. `$input` was empty.
- The `if` filter does not mind capitals: `.Claude\Rules` matched `.claude/rules/**`.
- `CLAUDE_PLUGIN_ROOT` is not set in the PowerShell tool, so Claude needs the full path of a script. The line at the start of a session gives it.
- Once in a session the app says by itself that Git Bash was not found and that a hook written for bash may fail. That cannot be switched off from the plugin without `"shell": "powershell"`, which would break Mac and Linux.
- Windows has a `bash.exe` of its own in `System32`, the starter of its Linux. It is not Git Bash. The test takes it away too.

## How it is built

- **One text per hook, for both shells** (`plugin/hooks/hooks.json`). sh and bash run the first part and leave at `exit`. PowerShell takes that part for a comment and runs the part behind it. The first part is the old command, unchanged. `dev/test_hook_text.py` checks this in every shell of the machine it runs on.
- **`plugin/hooks/win/find-secret.ps1`**: the rules of `secret-guard.sh`, one by one. **`secret-guard.ps1`**: the hook. **`si.ps1`**: rules, session start, reminder, `note`, `history`, `undo`, `pause`, `resume`, with the files, formats and answers of `si.sh`. Texts that both show are read from `si.sh`.
- **A change to a guard rule in bash has to be made in PowerShell too.** `python dev/test_windows.py both` fails when bash refuses something that PowerShell lets through.

## Where PowerShell and bash differ

The PowerShell guard is the stricter one in each case:
1. Paths count whatever their capitals. The bash guard lets `.Claude\Rules` pass, which on Windows and on most Macs is the same folder.
2. A no-break blank and the other kinds of blank count as one. Bash wants a plain one.
3. A long value in which letters and digits keep changing is no name, whatever stands beside it. Bash means the same and misses it: `name_by_parts` writes `d` for each digit and then takes that `d` for a small letter, so it never counts a change between a letter and a digit. Rare: 0 to 3 in 15,000 made-up lines.
4. A text whose check stops with an error is refused.

The helper:
5. A carriage return or another control character inside a fact or in `--found` becomes a blank. In bash a line end in `--found` gets into the note file and the history as it is.
6. The same fact with an accented letter in capitals (`RÉGION` for `région`) is "already saved" in PowerShell. Git Bash takes it for another one and saves it twice.
7. Not there: the welcome's other parts, digest, notes check reminder, look back, moving long notes out of the session, repeated workflows, updating the notes page, `repo-off`, notes for Codex and Copilot, the line for a subagent, `--scan`. The session start says so.
8. In a git repo without `git` on the PATH a note for that repo is refused, because nobody can tell whether git tracks `CLAUDE.local.md`.
9. A note file that is not UTF-8 is left alone.
