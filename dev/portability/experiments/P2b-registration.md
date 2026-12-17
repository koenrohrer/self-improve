# F54. Configured Copilot command rehearsal

Offline plan. No installation, live discovery, inference or new host writes.
The prior marker fixture called its script directly. Here place one
version 1 JSON file in each temporary COPILOT_HOME/hooks directory,
read the file back and launch the declared command. Use the real
helper and a script path containing spaces and a single quote.

Use the [GitHub command and event reference](https://docs.github.com/en/copilot/reference/hooks-reference)
and [VS Code Copilot harness guide](https://code.visualstudio.com/docs/agent-customization/hooks).
Exercise direct exec plus args and a quoted POSIX command via Bash,
each with sessionStart and the SessionStart alias. The event name
selects the input format. The launch form does not identify the host.
Do not extrapolate to PowerShell, Local agents or editor discovery.

For each of the four independent profiles require one exact fresh
context, one after correction, one after explicit inverse and silence
for resume, opt-out, removal, wrong dialect and wrong working directory.
Read only a fixture configuration matching the expected executable and
arguments. Detect duplicate registrations, both aliases, extra prompt
hooks, mixed command forms and wrong argument binding before launch.
These are harness checks, not predictions of host error handling.
Prove a broken quote or mismatched dialect fails a positive control.
Reject on any wrong output, stderr, changed note, log or repo bytes.
Rerun prior direct cases and native Codex transport. Keep the owner
parked. No model decision or support claim follows.
