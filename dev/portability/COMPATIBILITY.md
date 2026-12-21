# Your Agent compatibility evidence

Status applies only to the named capability and build. All inputs were
synthetic. Level 1 is configuration, 2 discovery, 3 invocation, 4 returned
payload, 5 consumption, 6 outgoing request and 7 model behavior. Level 6
uses local scripted providers. No new adapter is approved for everyday use.

| Host and capability | Status | Evidence and limit |
| --- | --- | --- |
| Claude Code existing store, explicit edits | VERIFIED SYNTHETIC | [Staged 0.2.111 helper](experiments/paired_hosts.py), no Claude session |
| Claude Code native session with the paired adapters | NOT TESTED | No live session or change to plugin |
| Codex CLI 0.179.0 fresh, fork, resume and clear | VERIFIED NATIVE | L6 [lifecycle](probe_lifecycle.py), [history](experiments/shared_history.py) on Mac |
| Codex CLI 0.179.0 terminal warnings and context limit | VERIFIED NATIVE | [Four terminal cases](experiments/terminal_notice.py), [budget](experiments/topic_transport.py) 8192 bytes inline by default, file spill at lower host limit |
| Codex CLI 0.139.0 automatic delivery | BLOCKED | L6 fork gave startup and both revisions |
| Copilot CLI 1.0.129 fresh diagnostic | VERIFIED NATIVE | L6 [paired requests](experiments/mac_shared.md), driver supplied freshness |
| Copilot CLI 1.0.129 autonomous delivery | BLOCKED | [Q31](experiments/copilot_history.md), startup lost on nine resumes, prompt duplication, [fork loses startup](experiments/copilot_fork.py) |
| VS Code 1.151.1 shared inventory | PARTIALLY VERIFIED | L2 [six-stage probe](experiments/vscode_harnesses.js), second root intermittently missing until restart |
| OpenAI.chatgpt 26.1215.61830 in VS Code | PARTIALLY VERIFIED | Empty window activation and session declaration. Bundled CLI tested separately. No editor hook receipt |
| Built-in Codex in VS Code | BLOCKED | [AHP](experiments/vscode_providers.cjs) required authentication at creation |
| Built-in Copilot in VS Code 1.151.1 | VERIFIED NATIVE | L6 [fresh user hook](experiments/vscode_turns.cjs), 16 requests including repeat, duplicate startup, edits, worktree and removal |
| Copilot repository hooks in VS Code | PARTIALLY VERIFIED | L2 [AHP](experiments/vscode_providers.cjs) both disabled in the restricted workspace |
| Copilot CLI plugin and user duplicates | VERIFIED NATIVE | L6 [plugin](experiments/copilot_plugin.py) two copies, unsafe together |
| CLI shell identity | VERIFIED NATIVE | [Codex](experiments/tool_events.py) and [Copilot](experiments/copilot_shell.py), fixed printf only |
| Session pause and duplicate suppression in paired reader | VERIFIED SYNTHETIC | [Command controls](experiments/paired_checks.py), no claim on host enforcement |
| Automatic new-host writes and undo | BLOCKED | D5, Q20, [pending pause cycle](experiments/pending_cycle.md) |
| New-host behavioral effectiveness | NOT TESTED | L7 gated on authorization and containment |

[Results and failures](CODEX.md) give the counts. Opt-out, edits and
removal concern fresh sessions only. Existing threads can retain text.
