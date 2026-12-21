# VS Code priority: one store, one fresh delivery

Question: can two isolated editor command adapters read a single helper-owned
store after correction and removal without copying it into either profile or
injecting the whole frame per prompt? Compare independent command results
to exact expected helper rows. Keep D1's existing ~/.claude/rules as the
physical store for now. No second writer, migration, watcher or network.
This is same-machine sharing. Separate machines and remote extension hosts
need an explicit future design.

Use [VS Code](https://code.visualstudio.com/docs/agent-customization/hooks),
[Copilot](https://docs.github.com/en/copilot/reference/hooks-reference) and
[Codex](https://developers.openai.com/codex/hooks/) as contract references.
Exercise synthetic fresh starts only. No installation or inference. Do not
enable Codex 0.139.0 (fork ambiguity) or Copilot 1.0.129 (new payload).
Require explicit per-adapter consent in addition to existing topic consent.
No checkout approvals in this first comparison. Keep private topics separate.

Use edd58cd helper scripts pinned by test_topic_budget in a temporary home.
Require identical decoded frames across Codex and both Copilot input shapes,
including after a real replacement, reversal and removal. No stale values,
private rows, workspace copies, registration duplicates or cross-host
suppression with equal raw IDs. A concurrent duplicate must emit at most
one frame and a healthy pair exactly one. Keep only empty per-host receipts
outside the notes and workspaces. Reject ambiguous IDs, non-startup sources,
untrusted event fields and working directory mismatch. Require zero extra
context from ten prompts and resume. Measure adapter output bytes separately
from provider history. Refuse reads during visible helper lock contention.
Failures block promotion. Real editor discovery, fresh identity, lifecycle,
provider cost and receipt retention are separate gates.
