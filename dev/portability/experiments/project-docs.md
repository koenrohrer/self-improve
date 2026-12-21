# F41. Two ways a repository note can reach Codex

Offline transport plan. Use a clean Linux Codex app-server, ephemeral
read-only threads, temporary Git roots, the existing hash-trusted
SessionStart fixture and a loopback sink ending requests before any
model response. No personal profile or change to user configuration.

Compare the [document discovery order](https://developers.openai.com/codex/guides/agents-md/)
with the hook. Seed distinct synthetic markers for AGENTS.md,
CLAUDE.local.md and CLAUDE.md in two disposable roots. Use the real
helper to create the local notes. Run each host setting with adapter
consent off then on. Require exact matching thread and hook receipts,
one HTTP request and no other repository marker. Count local markers
in developer context and elsewhere separately.

- Disable project documents for a baseline. Only the opted-in hook
  should emit the approved local marker.
- Enable default discovery with AGENTS.md present. Require its marker
  before interpreting any absence. Then remove AGENTS.md and check
  both Claude files at default settings.
- Configure CLAUDE.local.md as the fallback. Expect a native copy
  without the hook contribution and two copies with it. Restore
  AGENTS.md to check precedence.

Report actual counts. No positive discovery control means inconclusive,
never a finding that a file cannot load. Do not weaken sandbox settings
to make discovery work. Keep this separate from model experiments,
editor claims and new-host writes.

Independent cycle 14 control (F57). If testing Copilot adapter policy,
withhold on both new and resume until the host proves fresh history.
Keep synthetic positive cases on startup and test unknown fields.
No new Copilot support claim.
