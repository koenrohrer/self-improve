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
