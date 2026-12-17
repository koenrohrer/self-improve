# F52. Two windows editing a preference

Deterministic offline plan. Compare the 33cee25 operation using direct
get/store/delete with the same operation staged against a per-scope
revision. Use separate connections to a disposable SQLite database
for two simulated windows. Read back through a newly opened connection.
Use only synthetic fixtures and temporary profiles. No model or editor.

The [VS Code storage API](https://code.visualstudio.com/api/references/vscode-api#SecretStorage)
does not document a conditional multi-key commit. Use a SQLite
[write transaction](https://www.sqlite.org/lang_transaction.html)
as a test double for that stronger capability. This is neither a
proposal to store private values in SQLite nor proof a host supplies
the capability. No changes to the plugin or approval policy.

## Fixed cases

For each host label use both choices from one real helper note.
Start each case from a fresh database and one approved suffix.
Hold A just before its indicated operation. Let B finish before
releasing A. Use event barriers, no sleeps.

1. A stores the suffix grant. B approves color.
2. A cleans up a mismatched snapshot. B approves color.
3. A deletes during revoke. B approves color.
4. A stores the suffix grant. B revokes.
5. A stores the suffix grant. B revokes and explicitly reapproves
   the suffix, testing identical final content.
6. A stores the suffix grant. B approves color for another repo.
7. A reads the note during startup. B revokes.

## Counting and decision

Per case and host, record whether fresh reads match B, whether A
reported stale success, and whether A delivered stale content. In 1-5
and 7 the variant must withhold A or report conflict and preserve B.
In 6 both operations must succeed and remain scoped. Reject the
candidate on any failed check. Require at least one reproduced lost
choice in the direct control per host before drawing a comparison.
No statistical inference from forced orders. A pass warrants only
further offline work. Single-owner restart tests and real helper
regressions must still pass. Keep full authority rollback, actual host
ownership and live editor testing open.
