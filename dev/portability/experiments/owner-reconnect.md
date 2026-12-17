# F52. A window reconnects to the preference owner

Offline plan before testing. Run Node child processes with their own
[IPC channels](https://nodejs.org/api/child_process.html) and one
disposable SQLite database. Use synthetic scope labels, a real helper
note, simulated confirmation and no editor, installation or model.
Reuse the restart operation. The database stands in for an authority
able to serialize a [transaction](https://www.sqlite.org/lang_transaction.html).
This is not a proposed store of user data.

## Forced sequences

For each of the Codex and Copilot labels, approve one choice in repo A
and a different choice in B. Use a fresh random owner identity on each
start and a revision per scope. Require the following in each run.

- A request captured before another owner takes over fails both when
  replayed to the replacement with unchanged revision and when sent
  to the superseded process. No stale startup output.
- Within one owner, competing changes to A invalidate earlier requests
  even after an identical choice is restored. An outstanding request
  for B remains usable. A request cannot move to another scope.
- Stop the process after staging a change inside a transaction but
  before commit. Reopen and require the previous choice.
- Stop it after committing a revoke but before its acknowledgment.
  Reopen and require silence. A lost reply never counts as confirmation.
  Reject both old operations after reconnect. Fresh explicit approval
  must still work and B must retain its own choice.

Use deterministic checkpoints, no timed race. Repeat with the owner
check and the scope revision check independently omitted in scratch.
Each omission must break a control. Any unexpected acknowledgment,
stale delivery, wrong recovery or missed control blocks advancement.
Even a pass establishes only these orderings. No inference about
authentication, full database rollback, live editor behavior or
host support. Keep writes disabled.
