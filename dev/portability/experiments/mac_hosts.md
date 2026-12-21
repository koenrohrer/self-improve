# macOS native host compatibility, before execution

2026-12-18. No model inference, paid API, personal profile or credentials.
Question: which previous Linux capabilities exist on the installed Mac hosts?
Hypothesis: discovery and lifecycle APIs can differ by host build; discovery alone
will not establish command invocation or context delivery.

## Fixed checks and decisions

1. Reuse skill_discovery.py under its disposable HOME and CODEX_HOME. Require
   project-only A, personal A+B, removal after reload, and zero provider POSTs.
   Record .github and .copilot controls separately, including unexpected visibility.
2. Generate the installed Codex app-server schema in a disposable home. Inventory
   skills/list, hooks/list and lifecycle APIs before reusing newer-client probes.
   An absent API is unsupported on that build, never a fixture pass. If hooks/list
   exists, reuse active_transport.py with the pinned edd58cd helper; require all five
   exact request and isolation assertions. Do not alter the old probe to hide failures.
3. Launch the installed VS Code through its documented extension test entry point,
   with scratch HOME, CODEX_HOME, COPILOT_HOME, user data, extensions and repository.
   No sign-in, chat submission or model request. Inventory available APIs, built-in
   harness versions and supported commands. Use native read-only diagnostics for
   skill/hook discovery when available. Record API absence and authentication gates.
4. Evaluate fresh versus removed files, duplicate registration and workspace trust
   only where the native no-inference interface exposes them. Synthetic parsing or
   static source evidence never counts as native discovery or invocation.

Report exact build, command, assertions, failures and limitations. A failure blocks
only its capability claim. Preserve D5, D8, D9, Q20, consumed holdouts and plugin/.
No behavior patch, merge nomination, installation in a personal profile or inference.
Follow with the highest-value independent no-inference check exposed by inventory.

## Second attempt after native failures

The unchanged 0.139.0 run stopped at missing async metadata. A scratch
copy allowing that omission reached the sink but failed the first warning
check. The edd58cd helper uppercases generic titles only on Bash 4+.
Test both exact generic spellings across systems with the same marker,
slug and consent gates. Reject mixed case, different slugs and lowercased
fixed titles. Allow absent async metadata for the synchronous fixture
only and reject an explicit async handler. Require the original five
request checks unchanged and the paired reader controls. Rerun lifecycle
and peer probes separately, recording any incompatible stage.

## Successful tool lifecycle diagnostic

Use one fixed non-login printf in a read-only ephemeral app-server
thread, with a loopback scripted tool call and a fixed final message.
Compare unreviewed versus exact trusted fixture hashes. Require a matching
tool result containing the assembled sentinel for execution in each case.
Require zero receipts before trust and one each for SessionStart,
UserPromptSubmit, PreToolUse, PostToolUse and Stop with the same thread
and cwd after trust. Count shell thread binding separately. No model,
write or credential. A sandbox failure leaves execution inconclusive.
