# F54. Copilot startup transport fixture

Precommit before deterministic tests. No editor, installation, model
or new host writes. Use fresh temporary profiles with the real branch
helper. Reuse P2b_transport.frame. Exercise both documented command
inputs in the [GitHub hooks reference](https://docs.github.com/en/copilot/reference/hooks-reference):
camelCase sessionStart and VS Code compatible SessionStart. Pin the
dialect in the fixture command. Emit only top-level additionalContext
or an empty object. Never use userPromptSubmitted as a delivery path.
These are CLI contracts. No claim about any running VS Code harness.

## Controls and decision

For each input form run the seven Codex cases in fresh subprocesses:
original, corrected, removed, opt-out, malformed, ambiguous and restored.
Also check an explicit inverse correction restores the original bytes.
Compare exact outputs, including separation of a found instruction and
a repository line with a copied told marker. A prompt supplied on
startup must not change the frame. Check both startup and new.
No preference after removal, even when the log retains it.
Reject resume, foreign working directory, mismatched dialect, duplicate
or conflicting identities, wrong event, missing consent and invalid
data. Snapshot note, log and repository data across hook invocation.

Require every positive frame to match and every withheld case to emit
exactly an empty object. Require a scratch mutation allowing resume
and another mixing repo content into personal parsing to break tests.
Rerun the native Codex checks. No model evidence or P2b advancement.
The parked approval prototype stays out of this path.
