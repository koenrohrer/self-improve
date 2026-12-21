# F52 follow-up. Can a separate choice survive restart and revocation?

Offline plan before running. No installation, inference, personal
profile, launcher, new host writes or P2a changes. Use the branch
helper and temporary homes. Run each lifecycle operation in a fresh
Node process. A parent holds a synthetic extension storage map across
processes, separate from the workspace and helper files. Do not save
note text to that map. No real editor, encryption or durability claim.

## Design and reasoning

[VS Code commands](https://code.visualstudio.com/api/extension-guides/command)
can be invoked programmatically with arguments. Invocation alone cannot
prove a choice. Ignore command arguments. An injected editor UI must
confirm the exact fixed preference, host and scope. Require
[workspace trust](https://code.visualstudio.com/api/extension-guides/workspace-trust)
and host opt-in separately. Never show the dialog on a startup read.
Model the extension's [SecretStorage](https://code.visualstudio.com/api/references/vscode-api#SecretStorage)
get, store and delete methods. Do not trust an editable file as an
approval. Scope keys by host, profile and repository. Reuse origin.py's
fixed choices. Use a digest of the exact note and emit only the
independently selected value. Assume one serialized storage owner.
No installation or proposed dependency for all users follows.

## Decision rule

Exercise both host labels. Require no delivery before approval, after
dismissal with forged command arguments, in an untrusted workspace,
on opt-out, in another profile, host or repository, on corrupt or
unavailable storage, or after revocation and note restoration. Require
the exact approved value after restart. Check correction with the real
helper, observed rollback, and explicit reapproval. A stale dialog
must not approve changed content. No raw note or copied source label
may enter the stored record or output. Record interrupted revocation
separately. A failed delete cannot count as success.

Any wrong delivery, missed positive control or false revocation claim
blocks advancement. A pass allows only a later editor feasibility test.
Characterize restoration of the storage map itself as a separate
negative control. Without an independent authority a replay of all
state can resurrect an approval. Never infer restart safety on a
real platform from this simulation.
