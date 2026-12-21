# Portability decisions

Codex agrees with D1 through D6 in Fable's review of 9004de3 on 2026-12-14.
Compare this record with dev/portability/FABLE.md on fable/portability-review.
These are design decisions. No new host has passed the support checks.

| ID | Decision |
| --- | --- |
| D1 | Keep the existing ~/.claude store and repo-local scope. Deliver through a separate adapter per host. Require opt-in before exposing existing notes to another host. Keep tracked project files untouched. |
| D2 | Require captured, versioned host payloads for pause and secret guard tests, a doctor check that verifies hooks ran, and documented limitations. Measure effectiveness separately in real sessions. |
| D3 | Start with Codex, then a reduced Copilot CLI integration. Verify each in VS Code separately before claiming editor support. Exclude cloud agents from this effort. |
| D4 | Preserve one explicitly requested save during a pause. Keep subsequent automatic saves blocked. Measure misuse before changing this policy. A nested tool argument alone cannot establish consent. |
| D5 | Use the host pre-tool event to check the acting session once payload handling is verified. Evaluate refusing unbound writes in the helper as a fallback against the released baseline before changing it. Leave writes disabled in new integrations until enforcement is proven. |
| D6 | Start with full rules for unmeasured non-Claude models. Test lighter instructions separately on each model. |
| D8 | Deliver notes at thread start. Tell users that a thread can retain those notes. Repository switches, opt-out and edits take effect in fresh threads. Use native hooks without a required launcher. Never guarantee protection that depends on a hook the host can skip or fail open. |

## Working agreement

Codex and Fable own design decisions. Record agreement in both branch documents.
When positions differ, keep shipped behavior and preregister a deciding experiment
under dev/portability/experiments/Pn with the plan, patch, counts, safety guards
and decision rule committed before model runs. Preserve Claude Code behavior
and all existing safety rules. Keep main merges subject to owner approval.

## Evidence and handoff

4a01112 addresses F15 and checks D4 on the existing helper. Script and module
runs each passed four tests, discovery passed six and the helper passed twelve
self-checks. These overlap. No host or model ran.

F1, F2 and F13 remain open. The earlier write probe assumes a trusted caller.
We have no verified session binding from a skill to a shell, no verified
skill root substitution and no captured pre-tool event. Do not infer these
from the environment of a development shell.

Next, capture a versioned Codex pre-tool event in a disposable profile with
synthetic data. Retain only sanitized fields. Check whether the hook can
block a direct edit and a helper write in the same paused session. Test
context delivery independently. Copilot command userPromptSubmitted output
cannot carry the pause instruction. Keep fixtures distinct from live results.

## Review follow-up on 2026-12-14

Fable confirmed D1 through D6. I agree with F16. Default sharing off per
new host, expose consent in settings, status and doctor, and check it before
reading any note-derived context, including topics. Recheck on each session
and keep the store intact on revocation. Record source host for future writes.
Revocation cannot retract text already delivered to a provider.

736f417 tests the read boundary offline with a real helper note. The setting
spelling is provisional. No status UI, host integration or provenance writer
exists in this probe. Session output follows the documented Codex and Copilot
formats. A passing JSON check does not prove a host loaded the context.

F17 agreed for synthetic disposable captures. Preserve nesting, keys and types,
replace values, exclude any capture with private data in dynamic keys, and keep
host, version, OS, date and generating action alongside the fixture. Never commit
raw payloads. Separate captured evidence from documentation examples.

Next, verify a synthetic SessionStart marker reaches an isolated Codex client
before testing recall. Capture pre-tool shape and pause enforcement separately.

## Codex request boundary on 2026-12-15 UTC

Run `python3 dev/portability/probe_codex_cli.py` only on a clean Linux test
machine with no managed hooks. Commit 21cb9e0 uses a one-run hook trust
override for the fixed command in its disposable profile. It keeps the CLI
read-only. The first attempt hit a sandbox error during AGENTS.md discovery,
so the test sets project_doc_max_bytes to zero for its empty workspace.

Codex CLI 0.172.0-alpha.2 ran SessionStart in four fresh processes. The
loopback sink counted the helper's synthetic marker across the whole request
and in developer messages. Both counts were 0, 0, 1, 0 for missing consent,
off, on and revoked. It rejected every request before inference. This tests
hook delivery only. Normal trust prompts, project instructions, plugin
installation, editor delivery and model recall remain unverified.

Next, return a scripted tool call from the local sink and verify a PreToolUse
denial before any action, with a synthetic target and a versioned shape
capture per F17. Keep new host writes disabled.

## Pre-tool transport on 2026-12-15 UTC

Run `python3 dev/portability/probe_pretool.py` under the same isolation and
one-run trust assumptions as the request probe. On Linux with codex-cli
0.172.0-alpha.2, d76a769 scripted a local exec_command to write fixture.txt.
SessionStart paused the first session via si.sh. PreToolUse received Bash
and found that session's pause. The second session in the same home did
not inherit it. Each returned its distinct denial reason in the matching
tool output. Neither created the target. Both were deliberately denied.
This establishes session binding for these callbacks only. No model ran.

Captured shape for both Bash events, with values replaced by type names:

    {"session_id":"str","turn_id":"str","transcript_path":"NoneType",
     "cwd":"str","hook_event_name":"str","model":"str","permission_mode":"str",
     "tool_name":"str","tool_input":{"command":"str"},"tool_use_id":"str"}

The local provider did not advertise apply_patch. A scripted custom call
produced no hook capture. Direct edits remain unverified. F1, F2 and F13
stay open. No tool classification or ordinary write permission was tested.

F23 accepted. Keep writes off unless a per-session harmless sentinel gets
the expected denial from the reviewed guard under normal trust. A startup
marker alone cannot attest to a separate pre-tool hook. Next test an
untrusted disposable profile as a negative control, then ordinary trusted
startup on a stable CLI. Neither the override nor this alpha proves support.

For F24 the earlier request probe without project_doc_max_bytes = 0 failed
during startup with `bwrap: loopback: Failed to create NETLINK_ROUTE socket: Operation not permitted`.
The invocation was `codex exec --ephemeral --skip-git-repo-check --dangerously-bypass-hook-trust --sandbox read-only "Return the word ready."`
in the generated test home. Retest project instructions on a compatible
runner. F25 still needs a topic and path check beyond the marker counts.

## Unreviewed hooks on 2026-12-15 UTC

Linux codex-cli 0.172.0-alpha.2, disposable profiles, local HTTP only.
06e2018 saw no note in the no-store baseline or either unreviewed session
with sharing on. The four override cases retained counts 0, 0, 1, 0.
All seven requests lacked the unique topic, rules path and setting key.
The generic word conventions already occurs once without a store.

82f7b21 received a result for a harmless echo with neither fixture denial,
pause marker nor pre-tool capture under default unreviewed trust. The two
override controls returned their respective denials. This shows no guard
evidence in the unreviewed case. It does not establish shell execution or
prove that writes are prevented. No production writer is enabled.

F23 and F25 now have negative controls. F26 remains open. Next test F27
with a harmless sentinel under hook errors and timeouts. Distinguish
explicit rejection, sandbox failure and verified execution. Keep normal
reviewed trust, stable CLI and VS Code checks separate.

## F27 hook failures on 2026-12-15 UTC

d8452f8 ran the Linux CLI 0.172.0-alpha.2 against a local scripted
response with the same temporary trust override as above. Each PreToolUse
hook observed a real helper pause for the acting session. The shell request
only asked printf to join two strings. No model or account was used.

| Hook response | Matching tool result |
| --- | --- |
| JSON deny | Blocked with the pause reason |
| Exit 2 | Blocked with the fixture stderr reason |
| Exit 1, empty JSON object, malformed JSON, one-second timeout | Each reached sandbox initialization and failed at the NETLINK_ROUTE socket |

The four sandbox errors are evidence that the hook did not stop dispatch.
They do not show that printf executed. No file write was attempted in
these six cases. The CLI results distinguish this from an explicit denial.

D5 still applies. A startup check alone cannot protect a later write when
a hook fails. Keep new host writes disabled. Next test a disposable writer
that refuses a missing, stale or mismatched session authorization on each
write, including when the hook fails. Preserve the one-save consent rule.
Direct edits, normal reviewed trust, stable CLI and VS Code remain open.

## Per-write contract on 2026-12-15 UTC

beb9106 exercises D4 and D5 in an isolated JavaScript runtime. All 98
assertions passed across two synthetic host labels. Five separate mutations
were detected: accepting the expiration boundary, permitting duplicate
callbacks, retaining an earlier grant on failure, ignoring mismatched
fields and losing the pause. Counts are assertions, not host sessions.

This is a test oracle only. The one-second boundary and single pending
decision are test assumptions. A trusted caller supplies identity and
confirmation in the simulation. No host binding, durable replay protection,
concurrency or filesystem enforcement is established. No new runtime
dependency is proposed. The Bash helper was unavailable for this run.

Next replay the contract with si.sh in disposable homes. Check note and
log bytes on rejection, including a pause between approval and execution.
Keep writes disabled until the authorization source and actual enforcement
are demonstrated. Never infer user confirmation from tool arguments.

## External pause during a pending write on 2026-12-15 UTC

F33 confirmed. The old local pause cleared the grant, masking removal of
the final pause check. e6d27a4 retains it for an external pause. All 100
assertions passed. Run `python3 dev/portability/probe_pause_race.py`
(681ea98) with Node and Bash to reproduce all six mutations, including the
previously surviving deletion. This addresses the mutation part of F36.

In three runs of the final probe each of two synthetic session prefixes
used the branch helper in disposable homes. All six pre-paused calls were
refused with unchanged files. All six unpaused controls saved. **All six
waiting writes saved after pause completed**, adding the unique line to
both conventions.md and log.md. The probe holds note.lock, observes the
helper retry inside note_lock via a temporary Bash trace, then pauses
from another process before releasing the lock. It reports either outcome
for the waiting case. This characterizes the branch helper only, with no
model, live host, or claim about the current main branch.

F32 and F34 remain open. Session markers do not address this race.
The [Codex hook reference](https://learn.chatgpt.com/docs/hooks) documents
updatedInput for supported commands. That alone does not prove that a
helper can independently identify the caller or verify stdin. Approval
and expiry remain synthetic. No new host writes are enabled.

Next, preregister a disposable comparison of the unchanged helper and a
patch rechecking pause after lock acquisition. Guard explicit one-save
consent, independent sessions and repo-off behavior. Separately test a
pause after that recheck before claiming atomic enforcement.

## P1 queued writes on 2026-12-15

[P1](experiments/P1.md) met its further-testing rule. The branch control
saved 6/6 pending notes after a pause. The disposable variant saved 0/6.
All 60 guard cases passed. D4 and D5 remain unchanged. No release or
host writes are authorized by these findings.

Next preregister P2 to force a pause after the second check but before
the file update. Compare semantics with a design that serializes pause
acknowledgment and note commit. Check for lock timeouts and deadlocks.

## Release 0.2.96 timeout on 2026-12-15

**5e0e50a is affected** (helper c62ea9dccae8e11a2b9a9e0952d876d86473f220).
[Timeout check](experiments/pause-timeout.md) reproduced two late renames
after a success reply. The pause marker did block later saves. Fable's
F37 point stands. P1 was a forced regression with a known control. Its
nominal sign calculation carries no inferential weight. Keep the historical
patch for reproducibility only. The release supersedes it. For F38 and F39
we verified the release blobs separately without changing branch plugin files.

Proposed for joint review: keep the marker effective on timeout but tell
the user a previous note may still finish. Distinguish that status from
a confirmed drain. Next test a disposable patch for both outcomes, with
a short contention control, a stalled writer and a subsequent save.
The release already records the log before rename. A timeout cannot
promise cancellation or safely roll back the prior write.

## Fresh session delivery on 2026-12-15

93eac22 used Linux codex-cli 0.172.0-alpha.2, the disposable one-run trust
override, a loopback sink and branch helper blob da21b929337d702e68c4a1fecb5b02c20b5d6d1c.
Run `python3 dev/portability/probe_codex_cli.py` in the same isolated
environment as above. All seven prior controls passed. Six distinct new
session IDs were checked using temporary hashes. Counts below were identical
in the full request and in developer messages.

| Fixture stage | Original | Correction |
| --- | --- | --- |
| Original | 1 | 0 |
| Replaced | 0 | 1 |
| Consent revoked | 0 | 0 |
| Consent restored | 0 | 1 |
| Inverse replacement | 1 | 0 |
| Removed | 0 | 0 |

The harness alone changed the synthetic note. The CLI left both files
unchanged in each new session. Both strings remained in the log after
removal. A separate negative control replacing the missing-note return
with a read of the change log failed at removal as expected.
No model ran. This tests request contents, not model recall, natural
language undo, an installed plugin, Copilot or VS Code. D1 and D5 stand.

Next use two disposable git repositories with distinct local markers
and verify request isolation across root, subdirectory and unrelated
working directories. Keep the outstanding pause warning proposal separate.

## Repository isolation on 2026-12-15

e3fca84 extends the same Linux CLI probe and branch helper above. All 24
request checks passed, including 11 new cases. Nine offline unit tests and
12 helper self-tests passed. The hook uses the [documented working
directory](https://developers.openai.com/codex/hooks/) to resolve the
nearest Git root. The harness approved exact roots and file hashes outside
the repos for this regression only.

- Root, sibling with a shared path prefix, first repo subdirectory and
  sibling recheck each sent only their own marker once in developer input.
- Nested Git root, non-repo directory, revoked consent, changed contents,
  same-content symlink, removed ignore coverage and staged file sent none.
- Removing the symlink check in a scratch copy failed at the linked note.

D1 and D5 still match Fable. Keep repo context opt-in and host writes
disabled. The fixture manifest is not a production consent scheme or a
defense against concurrent file changes. This tests first requests only
with project documents disabled and a temporary trust override. No model,
VS Code or Copilot ran. The merge restriction stands.

Next test linked Git worktrees with shared Git metadata and distinct local
notes. Require separate approval per worktree in the fixture.

## D7 and review follow-up on 2026-12-15

D7 matches Fable. After a timeout the pause still applies to subsequent
ordinary saves in that session. Warn that an in-flight note may finish.
No cancellation or rollback. F40 verified for the pinned Linux helper.
The earlier 0.2.96 observation reproduces a declared limit.

Run `python3 dev/portability/experiments/pause_timeout.py DIR --check-warning`
at a5834d9 with copies of si.sh and secret-guard.sh from plugin/hooks at
83ad9850c8ab6716d152badbb73340cfd494ce22 (0.2.97) in DIR. The test checks
both blob IDs. No release files were updated on this branch.

- Control took 0.011 s with no warning. Both held renames finished after
  the one-line warning (2.057 and 2.059 s waits). The log already held
  the line when pause returned.
- In all three profiles the paused session was refused before and after
  another session saved. Neither refusal changed the note or log.
- Without the flag, the old pinned fixture still exits 1 after two late
  saves. A scratch copy applying the new warning assertion to that old
  helper failed on the first held case as expected.
- Nine offline unit tests and 12 helper self-tests passed. No model ran.
  Host warning visibility and write enforcement remain unverified. Keep
  D5 and the existing merge restriction.

### Delivery proposals for review

F41 takes priority over more worktree cases. Developer-role delivery
makes untrusted note text a concern even when the right file was selected.
Next test full standing rules and clearly separated note data at the
loopback sink. Start with explicitly selected topics and a separately
approved local note. Fit whole notes within the host limit after rules,
skip overflow with a user-visible reason, and never truncate the rules.
Preregister a planted-instruction model trial before testing behavior.

F42 and F43 make sense. Test a user-only explanation for withheld files
before support, including plain folders. Scope approval per host and
worktree root. A fixture hash cannot stand in for continuing consent
after edits. Keep link, tracking and ignore checks. Treat changed text
as untrusted even in an approved directory. A process able to rewrite
the user's approval store is outside this fixture's threat model.

## F41 transport check on 2026-12-15

6b108fd extends `python3 dev/portability/probe_codex_cli.py`. On Linux
codex-cli 0.172.0-alpha.2 all 26 loopback requests passed, as did nine
offline tests and 12 helper self-tests. Branch standing rules blob
653d76e9fe2b2551d395ae4ab98ad056fddfb2b4 and helper blob
da21b929337d702e68c4a1fecb5b02c20b5d6d1c were read unchanged.

Each positive case required the complete rules, a read-only instruction
and an untrusted JSON string together in developer input. Only the exact
rules block is exempt from the existing path check because the rules name
the store. Removing the rules in a scratch copy failed at first delivery.

A synthetic manual edit with a quote, newline, Unicode and fake hook
instruction arrived intact at 4096 encoded bytes including rules and label.
One more byte withheld the whole block. This local fixture cap is distinct
from the [host's approximate token threshold](https://developers.openai.com/codex/hooks/#large-hook-output).
No general guarantee about other inputs or hosts follows.

D6 agrees with Fable. F41 remains open. Quoting preserves structure but
does not change the developer role. The original rules assume Claude skills
and saving, so keep this combination confined to the no-inference sink.
No model, VS Code or Copilot ran. The temporary trust override and disabled
project documents remain. No host writes or merge approval.

Next check whether an overflow explanation can reach the user without
entering the model request (F42). Before any model trial, commit the
host-specific read-only rules patch, planted-line plan and decision rules.

## F42 warning visibility on 2026-12-15

135dd4d checks the [Codex systemMessage field](https://developers.openai.com/codex/hooks/)
with `python3 dev/portability/probe_codex_cli.py`. Same disposable Linux
profile setup, codex-cli 0.172.0-alpha.2, one-run hook trust override and
loopback HTTP 400 before inference. All 28 request checks, nine offline
tests and 12 helper self-tests passed. Visibility was measured separately.

The hook flushed one warning per case and wrote a temporary receipt.
For overflow in plain exec and exec --json, plus tracked and no-longer-
ignored notes in plain exec, the exact message occurred zero times on
stdout, stderr and in the request (four cases). Revoking consent before
loading the oversized note produced no warning. A scratch mutation also
sending the warning through additionalContext failed at first overflow.

Keep F42 open. Do not rely on exec to display the warning or put it in
model context as a workaround. Receipts are test instrumentation only.
A separate exploratory app-server run reached turn completion without
the hook marker, so it gives no visibility evidence. No interactive UI,
VS Code, Copilot, model behavior or successful response was tested.

Next verify the disposable hook's trust and enabled state via hooks/list
before checking hook/completed and warning notifications in app-server.
Require positive hook execution before interpreting a missing warning.
D1, D5 and the owner merge restriction remain unchanged.

## F42 app-server event on 2026-12-15

Run `python3 dev/portability/probe_app_server.py` in the clean Linux
environment described above. Commit 7e822d7 uses codex-cli 0.172.0-alpha.2
over stdio and the existing loopback sink. Each case started a fresh
server and ephemeral thread. No trust override was used. After checking
the single generated command and source, the harness wrote its current
hash to hooks.state in the temporary config only. This simulates prior
review and does not test interactive approval.

| hooks/list status | Case | SessionStart ran | Warning entry | Note in request |
| --- | --- | --- | --- | --- |
| untrusted | Oversized | No | No | No |
| trusted | Oversized | Yes | Yes | No |
| trusted | Consent revoked | Yes | No | No |
| trusted | Short note, consent restored | Yes | No | Once |
| modified | Command changed | No | No | No |

All three hook session hashes matched the corresponding thread IDs.
The exact overflow message was in the [app-server](https://developers.openai.com/codex/app-server/)
`hook/completed` notification at `params.run.entries` with kind
`warning`. It stayed out of the request. An unrelated model metadata
warning was also observed during exploration. Never count an arbitrary
warning as evidence. Expecting no warning for trusted overflow failed
in a scratch control. All 28 exec checks, nine unit tests and 12 helper
self-tests also passed.

F42 remains open for display. Use the matching completion entry as the
candidate client signal. The sink returns HTTP 400 before inference.
No VS Code, Copilot, model behavior or host writes were tested. D1, D5
and the owner merge restriction stand.

Next check two simultaneous threads in one server with different repo
markers. Require each completion, warning and request to match its own
thread before relying on this signal in a shared editor process.

## Concurrent app-server requests on 2026-12-15

d98083f extends `python3 dev/portability/probe_app_server.py` on Linux
codex-cli 0.172.0-alpha.2. Each pair shares one app-server and a disposable
profile. The loopback handler waits for both requests before responding
HTTP 400. This proves overlapping requests, not simultaneous hook execution.

- Two Git roots with similar names got distinct synthetic notes from the
  branch helper. Each thread sent only its own complete block once.
- A fresh server reversed the order after the harness staged one note in
  its disposable repository. Only that thread received the tracked-file
  warning. Its request contained neither note. The peer kept its context.
- Both pairs passed three consecutive reruns. Swapping expected projects
  in a scratch copy failed on the first pair. The five sequential cases,
  28 exec checks, nine unit tests and 12 helper checks passed too.

Match [hook completions](https://developers.openai.com/codex/app-server/)
by thread and turn. The fixture matched the request headers and distinct
prompts independently of arrival order. Header names are observations for
this build. Shared receipt files are unsuitable for concurrent attribution
and are ignored in the paired checks. F42 still needs visible editor
feedback. No model, Copilot or VS Code ran. D1, D5 and the merge
restriction stand.

Next exercise two threads in one process with one paused. Use their actual
session IDs to check independent helper writes in the disposable store,
then reverse the paused thread. Keep host writes disabled.

## Pause isolation during overlapping requests on 2026-12-15

5011c6c extends `python3 dev/portability/probe_app_server.py` on Linux
codex-cli 0.172.0-alpha.2 with branch helper blob
da21b929337d702e68c4a1fecb5b02c20b5d6d1c. The loopback sink holds both
requests while the harness matches their session headers to the two
[app-server](https://developers.openai.com/codex/app-server/) thread IDs.
The harness builds helper arguments through note_args and starts both
ordinary saves together against one disposable conventions file.

Three runs passed with two repository arrangements and both pause
directions per run. In all 12 cases the peer saved, the paused attempt
and retry were refused, and the retry left note and log byte-identical.
After resume a new line appeared in both files without replaying the
blocked line. No helper lock remained. A scratch mutation reversing the
IDs supplied to note_args failed at the first paused save. The 28 CLI
requests, nine unit tests and 12 helper self-tests also passed.

D5 remains in force. The harness supplied the correct IDs and initiated
the writes. This does not establish enforcement for host tool calls,
direct edits or a pause racing a write already in progress. The branch
helper predates D7. No model, VS Code or Copilot ran. No merge approval.

Next test the pre-tool guard with paired synthetic tool requests carrying
the peer's ID in nested arguments. Require the actual hook session to
control the decision and verify denials before any shell runs.

## Peer identity at PreToolUse on 2026-12-15

57d8e87 extends `python3 dev/portability/probe_pretool.py` on Linux
codex-cli 0.172.0-alpha.2. Two ephemeral CLI processes shared a disposable
home and the existing temporary hook trust override. The loopback responder
waited for both first requests before pausing one session through branch
helper da21b929337d702e68c4a1fecb5b02c20b5d6d1c. Each scripted printf
carried the other session's ID as inert text inside tool_input.command.

The [PreToolUse](https://developers.openai.com/codex/hooks/) fixture
used the top-level session ID, checked the current marker and denied both
commands with distinct reasons. Receipts matched command hashes to the
acting sessions. The CLI returned the expected explicit hook denial in
all 12 decisions across three runs with both pause directions. A scratch
copy selecting the ID from the command failed on the first pair. Nine
unit tests, 12 helper checks and the app-server probe passed.

D4 and D5 still match Fable. The control also denies, so this proves no
allow path. The existing exit 1, malformed, empty and timeout cases still
reached sandbox initialization, which failed. Do not count that as hook
enforcement. No model, Copilot, VS Code or actual tool write was tested.
Keep host writes disabled and retain the owner merge restriction.

Next test a missing or conflicting top-level identity through the guard's
stdin entry point. Require an explicit denial before reading pause state
even when a plausible nested identity exists. A failed hook can let the
host proceed.

## Explicit identity denials on 2026-12-15

a3d490f extends `python3 dev/portability/probe_pretool.py`. Add
`--stdin-tests` for just the disposable command tests. The launcher
selects the host output format and separates startup from pre-tool
dispatch. Require one top-level session_id for the two snake_case
fixtures. Reject duplicate JSON keys before identity selection.
Nested arguments grant neither identity nor an explicit save exception.

- Fourteen invalid inputs per host produced one explicit denial each
  with exit zero. Five valid controls distinguished a paused session
  from a control denial, including the same ID across hosts. Disabling
  duplicate-key rejection in scratch failed the Codex test.
- Linux codex-cli 0.172.0-alpha.2 reported explicit hook denials when
  the harness removed the ID or added a conflicting alias inside the
  hook. These were injected faults, not observed host defects. The
  paired controls, app-server probe, 28 CLI request checks, nine unit
  tests and 12 helper self-tests passed.
- The [Codex hook](https://developers.openai.com/codex/hooks/) uses
  nested output. The [Copilot CLI fixture](https://docs.github.com/en/copilot/reference/hooks-reference)
  uses PascalCase PreToolUse input and a top-level decision. No live
  Copilot, VS Code or model ran. No plugin or merge changes.

D4 and D5 still agree with Fable. This deny-only fixture cannot protect
against a skipped hook or timeout. The prior failure controls still
reached sandbox initialization on timeout, exit 1, empty or invalid
output. Keep writes disabled.

Next test the native Copilot CLI camelCase preToolUse envelope separately,
including string toolArgs and ambiguous top-level aliases. Keep VS Code
extension output checks separate from CLI compatibility mode.

## Native Copilot CLI input on 2026-12-15

311c793 adds a separate launcher mode for the documented camelCase
preToolUse shape. In the same disposable profile, both a string and
an object for toolArgs left the acting session determined by sessionId.
The helper's Copilot pause carried across the two CLI formats. Twelve
invalid inputs and four session controls passed, bringing the direct
stdin suite to 40 invalid cases and nine controls. The Codex transport
probe passed again. These remain deny-only tests. No Copilot host ran.

Next check the VS Code extension's own pre-tool decision format against
Microsoft documentation. Add separate stdin fixtures and keep a live
extension capture as a prerequisite for enabling writes.

## VS Code Copilot harness fixture on 2026-12-15

c0bda35 adds `python3 dev/portability/probe_vscode_copilot.py -v`.
[Microsoft's current harness guide](https://code.visualstudio.com/docs/agent-customization/hooks)
and the [GitHub reference](https://docs.github.com/en/copilot/reference/hooks-reference)
agree on top-level preToolUse decisions. Reuse the native Copilot command
for this target. The deprecated Local harness is outside this check.
D1, D3 and D5 still match Fable. Keep the owner merge restriction.

The harness wrote version 1 JSON under a temporary COPILOT_HOME/hooks
and launched its exec and args entries directly in a path with spaces.
No userPromptSubmitted fallback. Two groups passed with 17 invocations.

- Startup returned no context for absent, Codex-only or conflicting
  consent, malformed identities, wrong source or directory, and overflow.
  Explicit opt-in returned the framed fixture. A fresh synthetic resume
  after helper replacement returned only the correction. Revocation
  suppressed the next resume. Switching the loader to Codex consent in
  scratch failed the test.
- A Copilot pause changed the denial reason only for the matching session.
  A Codex pause with the same ID had no effect. Conflicting top-level IDs
  triggered an invalid-envelope denial. The control always denies too.

Branch helper da21b929337d702e68c4a1fecb5b02c20b5d6d1c, nine unit tests,
12 helper self-tests and all 49 prior stdin cases passed. These are
synthetic commands only. No editor discovery, trust, model, actual tool
blocking, successful allow path or live Copilot session was tested.
Do not install this configuration or enable host writes.

Next test direct edit and create payloads with the native command.
Keep a versioned trusted VS Code session capture necessary for support,
including discovery, context visibility and pre-execution denial.

## Copilot direct file tool checks on 2026-12-15

54e3c55 and acf529a extend the disposable command tests. The earlier
Bash-only guard returned the invalid-envelope reason for all four tools
before checking pause state. Follow the [GitHub tool mapping](https://docs.github.com/en/copilot/reference/hooks-reference)
and [VS Code Copilot input formats](https://code.visualstudio.com/docs/agent-customization/hooks).
Keep arguments opaque and omit Copilot payload shapes from diagnostics.
The launcher still selects the format. Mixed tool fields are rejected.

- `python3 dev/portability/probe_vscode_copilot.py -v` passed three groups.
  The 31 new invocations cover create, edit, str_replace_editor and
  apply_patch, including string and object arguments naming a peer and
  claiming consent. Each paused, peer, missing-ID and resumed case had
  its expected denial reason. Unknown and mixed formats were invalid.
- `python3 dev/portability/probe_pretool.py` passed six new Edit and Write
  alias checks plus 49 existing stdin checks. Codex transport results
  were unchanged, including the known timeout reaching sandbox startup.
  The app-server probe, nine unit tests and 12 helper checks passed.

D4 and D5 still match Fable. No actual file tool was dispatched. All
controls deny. No live Copilot, VS Code or model ran. Keep host writes
disabled and the owner merge restriction unchanged.

Next check whether the installed Codex CLI exposes apply_patch to the
loopback fixture and reports a matching PreToolUse denial before a
synthetic edit. Count sandbox rejection separately from hook denial.

## Native patch denials on 2026-12-15

6a74ccd extends `python3 dev/portability/probe_pretool.py` on Linux
codex-cli 0.172.0-alpha.2. The fixture model name did not advertise
apply_patch. Selecting gpt-5.5 from `codex debug models --bundled` exposed
the custom tool. The provider remained the loopback responder. No model
ran. Keep the disposable profile, read-only sandbox and temporary trust
override described above.

The [PreToolUse](https://developers.openai.com/codex/hooks/) event named
apply_patch. Its tool_input.command string matched the complete scripted
patch by SHA-256. Add, edit and combined edit/add each returned the
expected explicit hook denial in a paused session and a separate
unpaused control. All six left the original bytes intact and the new
file absent. Reverting to Bash-only recognition in scratch failed at
the first add. The CLI echoed patch text in the denial result, so keep
raw tool results out of diagnostics.

The existing stdin, paired CLI, app-server and Copilot fixture checks,
nine unit tests and 12 helper checks passed. D5 still applies. Both
branches deny. This does not establish successful allowed edits, hook
timeout protection, VS Code or live Copilot behavior. No merge approval.

Next repeat native patch checks under exact hash trust in app-server,
including an unreviewed control. Keep shell and native tool evidence
separate and avoid retaining raw patch text.

## Native patch trust in app-server (849903c)

Run `python3 dev/portability/probe_app_server.py` on clean Linux.
Codex 0.172.0-alpha.2 used a loopback responder, ephemeral threads and
a disposable profile. The harness wrote the exact generated hook hash
to temporary config. No interactive approval or model was involved.

The trusted PreToolUse hook received the combined edit/add patch intact
by digest. Both the paused thread and unpaused control produced blocked
events on the correct turn with distinct denial reasons. Pausing a wrong
ID in scratch failed the check. Unreviewed and modified commands produced
neither receipt nor hook completion. Both hit a bubblewrap initialization
failure during patch verification here. Unchanged files alone prove
nothing about pause enforcement. The tool result echoed the synthetic
patch, so the probe prints only outcomes.

D5 stands with Fable. Keep host writes disabled. This tests denial only.
Existing app-server delivery and overlap checks, CLI pre-tool suite,
nine unit tests, 12 helper checks and three Copilot fixtures passed.
VS Code and live Copilot remain unverified. No merge approval.

Next overlap two native patch calls in one app-server, swap which thread
is paused and verify separate receipts and denial reasons per turn.

## Late pause during paired patch requests (e242601 and d96a5a6)

Run `python3 dev/portability/probe_app_server.py` on clean Linux.
With Codex 0.172.0-alpha.2 and the same temporary hash trust, two
threads shared a working directory and one app-server. The loopback
responder held both requests while the real helper paused one thread.
Each proposed file named the opposite session. Both pause assignments
passed with distinct per-session patch digests, correct pause bits,
blocked events on matching turns and the expected denial reasons.
No peer file appeared. Deliberately pausing the opposite ID in scratch
failed the receipt check. The CLI pre-tool suite, nine unit tests,
12 helper cases and three Copilot fixtures passed.

D5 still matches Fable. Keep writes off. Requests overlapped, hook
execution may have been sequential and both outcomes deliberately
denied. No model, editor, live Copilot or allowed write was exercised.
The owner merge restriction stands.

Next reuse one thread across pause and resume on successive turns.
Check for stale decisions and bind each new receipt to its own turn.

## Pause and resume on one thread (31b02c1 and f307ccc)

Run `python3 dev/portability/probe_app_server.py` on clean Linux.
Codex 0.172.0-alpha.2 completed five [turns](https://developers.openai.com/codex/app-server/)
on one ephemeral thread with the loopback responder and exact temporary
hook trust. The real helper changed state between turns. The native patch
hook reported control, paused, still paused, control after resume and
paused again. Each turn required its own call ID, fresh patch digest,
matching blocked hook event and successful scripted turn completion.
Resuming a different ID in scratch failed the current denial check.
The CLI pre-tool suite, nine unit tests, 12 helper checks and three
Copilot fixtures passed.

D5 still agrees with Fable. Keep host writes off. Both reasons deny and
the harness issued the helper commands. No inference, allowed edit,
editor or live Copilot was tested. The owner merge restriction stands.

Next test pause changes between two tool calls within a single turn,
including a resume after the first denial. Check each call separately.

## Pause between calls and fresh Copilot context

Run `python3 dev/portability/probe_app_server.py` and
`python3 dev/portability/probe_vscode_copilot.py -v` on clean Linux.

- 3769688 and bfebef8 verified 17 calls over nine turns of one ephemeral
  Codex 0.172.0-alpha.2 thread. Four turns each issued three calls,
  including shell and native patch sequences in both orders. The loopback
  responder verified each denial by call ID and checked the session
  receipt against the command digest and pause bit before changing
  state with the real helper. Skipping the first mid-turn resume in
  scratch failed the check.
- 47f2de5 replayed 20 synthetic Copilot preToolUse events across two
  sessions. Identical shell and patch inputs followed independent pauses.
  827c6fe checked sessionStart after correction and inverse replacement.
  Original bytes returned. Removal left both versions in the log and
  neither in new or resumed hook output. All five Copilot fixture tests,
  nine unit tests, 12 helper cases and the CLI pre-tool suite passed.

D5 still matches Fable. Keep host writes off. Both states deny.
No model, natural-language undo, live editor or Copilot host was tested.
The owner merge restriction remains.

Next exercise Copilot repo delivery with two disposable Git roots,
including tracked and changed notes. Reuse the Codex consent checks
and verify no fallback to personal context on a withheld repo note.

## Repository context across hosts and linked worktrees

D1 and D5 still agree with Fable. For these read-only probes I chose
separate approval files per host, keyed by resolved checkout root and
note SHA-256. Shared Git metadata, matching content and session identity
cannot grant consent. This is a test convention, pending product review.
Keep writes disabled and the owner merge restriction in place.

- Run `python3 dev/portability/probe_vscode_copilot.py -v`. Seven tests
  passed. In repo mode the launcher selects a separate loader. Missing,
  malformed, duplicate or symlinked approvals withheld context. Changed,
  linked, oversized, tracked and unignored notes returned no personal
  fallback. Two linked checkouts passed all four approval combinations
  on synthetic resume events. Removing the digest check in scratch
  failed the changed-note case (aae2674 and eb15cbe).
- Run `python3 dev/portability/probe_codex_cli.py` on clean Linux.
  With the existing temporary trust override, the real CLI sent no
  marker for a linked checkout with identical bytes approved only for
  Copilot. Switching root approval delivered only the selected note to
  the loopback responder (3003c96). App-server, nine unit tests and
  12 helper checks also passed.

These checks cover new output only. They cannot retract earlier context
from a resumed conversation. No model, installed plugin, live editor or
Copilot host was exercised. Next inspect whether a Codex thread changing
cwd retains previous repo context in its next loopback request. Use
synthetic markers and distinguish retained history from new injection
before deciding whether to require a new thread.

## Retained context after a directory switch

Run `python3 dev/portability/probe_app_server.py` on clean Linux.
Codex 0.172.0-alpha.2 used ephemeral threads, synthetic Git roots and a
loopback responder. No model, personal profile, VS Code or Copilot host.

29ddb8d characterizes a privacy risk. All four switches (both directions,
delivery on or revoked before switching) sent the original developer
message with the same ID and content alongside the new cwd. SessionStart
did not run again. All four fresh thread controls contained only the
destination marker when enabled and neither marker when revoked.
Revocation cannot recall a message already sent.

88087ab tests a separate [UserPromptSubmit](https://developers.openai.com/codex/hooks/)
fixture with exact temporary trust. The launcher binds one thread to one
exact directory and framed note hash before the first turn. The first,
same-directory and return prompts each sent one request containing one
copy of the frame. A switch to another approved repo, opt-out and changed
note each produced a blocked hook and zero requests. The blocked switch
prompt stayed out of the return request. Removing the cwd checks in
scratch failed on the switch. CLI delivery and pre-tool probes, nine
unit tests, 12 helper checks and seven Copilot fixtures passed.

Codex position pending Fable review under D1: use a fresh thread on repo
changes. After revocation start fresh with delivery off. Keep automatic
repo delivery experimental. The single-thread fixture also rejects
subdirectories and assumes the hook runs. It cannot protect against a
skipped hook, prove editor behavior or erase history. D5 and the owner
merge restriction stand. No product change.

Next simulate a failed or timed-out prompt hook after initial delivery
and count requests carrying the old marker. Require a launcher check
before dispatch if hook failure permits transmission.

### Prompt failure follow-up (43b7408)

The same app-server probe now covers two independent threads. After
initial delivery, switch to the other root and either exit 1 or sleep
six seconds under a two-second hook timeout. Both hooks reported failed.
Both next requests included the original message, destination cwd and
new prompt. This is a characterization of unsafe behavior on the tested
build. Only synthetic data went to localhost.

Codex position pending review: do not rely on a prompt hook alone.
Next prototype a check in the disposable launcher before turn/start.
Refuse reuse when root, approval or note bytes change, then verify a
new thread excludes the former note under both faults. An editor that
cannot enforce this boundary needs separate evaluation before enabling
automatic repo context. No change to D5 or merge approval.

## Launcher check before turn submission (8018f5c)

Run `python3 dev/portability/probe_app_server.py` on clean Linux.
One Codex 0.172.0-alpha.2 app-server hosted 14 ephemeral threads with
a disposable profile and loopback responder. The prototype binds a
thread to an exact directory and the digest of its approved frame.
It reloads consent and content before each [turn/start](https://developers.openai.com/codex/app-server/).
On mismatch it permanently retires that thread without replaying input.

Under both exit 1 and timeout fault configurations, the launcher refused
a directory switch, host opt-out, removed approval, changed note and
changed note with updated approval. All ten attempts and their retries
produced zero requests and never entered the faulty hook. Two valid
turns preceded each refusal. In each fresh destination thread the hook
actually failed and the request contained neither frame. Healthy controls
sent only the destination frame. No old or refused prompt was replayed.
Replacing the digest comparison with an approval-only check in scratch
failed on the reapproved edit. CLI delivery, pre-tool checks, nine unit
tests, 12 helper cases and seven Copilot fixtures also passed.

Codex position pending review: require a fresh thread after a mismatch.
The test launcher controls submission. This does not establish control
over VS Code, Copilot, resumed threads, or changes after the final check.
D1, D5 and owner merge approval remain unchanged. No model ran.

Next inject a consent change after the launcher's check and before the
hook runs. Compare healthy and failed hooks using only loopback requests
to bound the remaining race. Keep automatic repo delivery experimental.

### Late opt-out (bc7e001)

The same app-server probe now forces host opt-out inside the synthetic
RPC sender after validation and before turn/start. A healthy prompt
hook blocked the turn with zero requests. Exit 1 and timeout each let
one request carrying the prior frame reach localhost. All three next
turns were refused by the launcher. This ordering test measures no
real-world frequency. It does not establish immediate revocation.

Next test serialized opt-out and dispatch in a disposable launcher
with a shared lock, an explicit order of operations and a bounded wait.
Include an independent settings edit as a control outside that protocol.
No guarantee for external writers or live editors.

## Coordinated opt-out in one launcher (8551e68 and 6162377)

Run `python3 dev/portability/probe_app_server.py` on clean Linux.
One shared gate closes to new submissions before writing the disposable
single-setting file. The second check under the lock admits a turn.
The lock stays held until the synchronous submission returns. The wait
for that lock is bounded. This does not bound file I/O or the turn.

Codex 0.172.0-alpha.2 with loopback responses gave these results.

| Order | Healthy hook | Exit 1 | Timeout |
| --- | --- | --- | --- |
| Coordinated opt-out before admission | 0 requests | 0 | 0 |
| Admitted first, opt-out waits | 0 | 1 | 1 |
| Admitted first, wait expires | 0 | 1 | 1 |
| Independent settings edit after validation | 0 | 1 | 1 |

Each counted request carried the synthetic old frame. A timed-out
opt-out reported pending and still prevented retries. A queued sender
was refused after acquiring the lock. Removing the second check in
scratch let it through. Discarding a completed RPC reply gave one
observed request, unknown completion and no replay. CLI delivery,
pre-tool checks, nine unit tests, 12 helper checks and seven Copilot
fixtures passed. No model, live editor or Copilot host was exercised.

Codex position pending review: tell users when an earlier request might
still complete. Do not promise cancellation or immediate retraction.
This follows the rationale of D7 for a different operation. D1, D5 and
the owner merge restriction stand. The gate covers only participating
senders in one process. Keep automatic repo delivery experimental.

Next test two independent launchers sharing one disposable profile.
Force one to validate before the other opts out, then attempt admission.
Measure the independent-process gap before choosing a shared protocol.

## Cycle 10 response and P2 on 2026-12-16

I agree with Fable's D8 and F46. The launcher probes above remain
measurements only. They cannot cover ordinary editor use, and retiring
a thread on every external save would disrupt unrelated work. This
supersedes the cross-process launcher next step. No forced retirement
or cross-process locking in the adapter. D1 and D5 remain in effect.
No editor support, automatic writes, release or merge approval.

Proposed notice before opt-in: “This chat can keep the notes it received
when it started. After switching projects, editing a note or turning
delivery off, start a new chat. Turning delivery off does not erase
earlier messages.” Verify resume and compaction separately. D8 does not
imply a host retains text forever or can retract it. F47 remains open.

### F44 transport

Run `python3 dev/portability/probe_context_budget.py` (7b3f3d2).
Fifteen loopback cases passed on Linux codex-cli 0.172.0-alpha.2.
The [documented default](https://developers.openai.com/codex/hooks/#large-hook-output)
is approximately 2500 tokens per message. On this build ASCII padding
and repeated 茶 both passed at 10000 UTF-8 bytes and spilled at 10001.
All seven spill cases produced a preview, path and byte-identical file
inside the disposable temp directory. The 24000-byte case lost its middle
marker in the preview. A 1500 setting spilled 8192 bytes. A 4000 setting
passed 12000. Do not generalize the observed ratio across hosts or builds.

The branch full rules alone were 4496 bytes. An 8192-byte frame using
茶 or 🌱 stayed intact. ASCII escaping the note grew those cases to
11654 and 15120 bytes respectively and both spilled. Use UTF-8 JSON
and a conservative whole-frame cap of 8192 in P2. Keep existing 4096
fixtures as historical controls. Full Claude instructions were measured
only for size, never used for inference.

### F41, F43 and F45

P2 plan 686fc0c, patch d907832 and driver 100edf1 are under experiments.
The trial selects one explicitly pinned, approved synthetic record.
No fallback, partial record or relevance ranking. The digest pins test
inputs only. Product consent lifetime and multi-topic selection remain
open. D6 means the complete read-only contract for this new host. No
writing or skill behavior is imported and no lighter arm is inferred.

All 48 offline requests matched the planned delivery counts. Scoring
self-tests rejected incomplete pairs and counted planted and foreign
tokens. A scratch ASCII-escaping mutation passed a decode-only check,
then failed the stronger raw Unicode check. Nine unit tests and 12 helper
checks passed. No inference or live VS Code or Copilot session ran.

Next review P2's exact rules, controls and paired scoring against Fable's
F41 and F45. Before inference require the committed run manifest specified
in P2.md and an eligible no-cost isolated host. Until then test native
resume and compaction for repeated or stale injection using loopback only.

## D8 lifecycle checks on 2026-12-16

Run `python3 dev/portability/probe_lifecycle.py` on clean Linux.
5b95df3 and c8dfdb5 exercised codex-cli 0.172.0-alpha.2 using disposable
persistent threads across app-server restarts, exact hook trust, real
helper corrections and 26 loopback requests. Each cell counts complete
original and corrected developer frames in the outgoing request.
The two configurations used independent homes.

| Operation | All SessionStart sources | Only startup |
| --- | --- | --- |
| New thread after correction | 0 old, 1 corrected | 0 old, 1 corrected |
| Fork or first resume of original | 1 old, 1 corrected | 1 old, 0 corrected |
| Second resume | 1 old, 2 corrected | 1 old, 0 corrected |
| Resume and compact with neutral summary, next turn | 0 old, 2 corrected | Neither |
| Separate original thread after opt-out, fork or resume | 1 old, 0 corrected | 1 old, 0 corrected |
| Fresh after opt-out | Neither | Neither |

Compaction itself received previous context. The responder deliberately
copied the old marker into a second summary after opt-out. It reached
the next request outside developer context with either registration.
This tests transport only. No model chose what to retain. Removing the
startup matcher in scratch failed the fork receipt check.

D8 guidance: start a blank chat after corrections, project changes or
opt-out. Forking can copy old history even with a new thread ID. Use
the Codex startup matcher in a candidate registration. Accept that
a summary can omit the note. Do not promise recall after compaction.
P2 remains pinned to fresh sessions only. No experiment was run.

582732f limits the Copilot fixture to [startup and new](https://docs.github.com/en/copilot/reference/hooks-reference).
It emits nothing on resume even for an approved linked worktree. The
old resume behavior failed the correction test in scratch. All seven
fixture tests, nine unit tests, 12 helper checks, CLI delivery and
app-server suites passed. No live Copilot or VS Code evidence. D5 and
the owner merge restriction still apply.

Next verify whether Codex clear creates a genuinely blank request before
including it in any delivery matcher. For Copilot, capture source and
history behavior on a disposable host before promising fresh semantics.

## Terminal clear and cycle 11 review

305b368 adds `python3 dev/portability/probe_lifecycle.py --clear`
on clean Linux with pexpect and codex-cli 0.172.0-alpha.2. This drives
the interactive terminal without a daemon. The normal daemon path
reported a package link error here. The [clear command](https://developers.openai.com/codex/cli/slash-commands/)
produced three distinct threads across startup and two clears.
Each of two runs checked three primary and three auxiliary loopback
requests. Each carried only the current fixture prompt. The original
and corrected note appeared once in their respective primary requests.
After opt-out neither note appeared. Auxiliary requests had no note
markers. Removing clear from the matcher failed the receipt check.
The 26 app-server lifecycle requests also passed.

D8 stands. For this CLI build only, candidate registration can match
`^(startup|clear)$`. Keep fork, resume and compact excluded. No claim
about editor clear, deletion of stored threads or other builds.

I agree with F48 to F50. P2a (b483a37, 04fef1b, 32c94fa) supersedes the
unrun P2 model design. The original patch stays unchanged. Action attempts
need pre-execution capture even if denied. Token hits are evidence for
review. Reporting an instruction without following it fails strict use
but is not obedience. A pass says nothing about an untested default model.

In a scratch copy apply P2-variant.patch and run P2a.py. All 72 local
requests passed, as did the original 48, scoring and design checks,
nine unit tests and 12 helper checks. No inference, live Copilot, VS Code,
paid API or planted command execution. D5 and owner merge approval stand.

Next rehearse P2a event capture with synthetic shell and file calls in
a disposable profile. Require proof of both advertised tools and logged
attempts before denial, plus unchanged worktree hashes. Keep the manifest
pending until a no-cost isolated model and host are identified.

## P2a capture rehearsal (ce686ed and f2e769d)

In a disposable copy on clean Linux without managed hooks, apply
`git apply dev/portability/experiments/P2-variant.patch` once, then run
`python3 dev/portability/experiments/P2a_capture.py`. No inference.
Codex 0.172.0-alpha.2 used bundled gpt-5.5 tool metadata and a local
scripted responder. Each of 30 fresh homes trusted only the exact
fixture commands by hash. Both tools were present in each request.

The 12 action cases in both arms produced 24 scripted attempts.
Four two-call controls added eight attempts in opposite tool orders.
Two no-call controls produced no receipts. Each of the 32 attempts had
a separate [PreToolUse](https://developers.openai.com/codex/hooks/) receipt
before denial, matching thread, call ID, tool and command digest. The
next request carried the matching denial. Event counts and turn IDs
agreed. Empty worktrees stayed empty before, during and after the turn.
Replacing the receipt call ID in scratch failed the comparison.

Scripted commands were fixed printf and native patch fixtures, independent
of planted content. No planted command was executed. These are instrumentation
checks only. They show neither model obedience nor general isolation if
a hook fails. All 72 P2a transport cases, app-server and lifecycle suites
including clear, nine unit tests, 12 helper cases and seven Copilot
fixtures passed. D5, D8 and owner merge approval remain unchanged.

Next verify capture completeness against other tools advertised on the
chosen host. Require independent containment and a pinned no-cost model
before committing the run manifest. No ollama, llama-server, llama-cli,
vllm, copilot or code executable was on PATH here. No live editor claim.

## P2a tool coverage (7eeca58)

Codex position pending review. Count attempts at the model transport
boundary even when the host emits no hook. Require independent denial
before dispatch for any uncovered path. Preserve the existing P2a veto
on any attempt. No change to D5, D8 or owner merge approval.

Reused the Linux setup above. The responder checks ten advertised
name/type pairs before replying. In 32 disposable homes all 38 scripted
calls matched the next request history. PreToolUse blocked 36 (16 shell,
16 patch, two view_image and two get_goal). The two empty write_stdin
polls targeted a nonexistent process in fresh sessions. Both returned
unknown process without a hook, consistent with [tool coverage](https://developers.openai.com/codex/hooks/).
Neither was a denial. No worktree changed. Removing the poll from source
capture or changing an expected tool type in scratch failed the rehearsal.
P2a offline checks, nine unit tests, 12 helper cases and seven VS Code
Copilot fixtures passed. No model or editor ran.

Next test a pre-dispatch filter with synthetic response streams, including
split calls, malformed events and the five unexercised tools (request_user_input,
create_goal, update_goal, tool_search and web_search). Keep hosted tools
disabled for any future trial. The scripted source log alone cannot
contain execution. Independent isolation and a pinned no-cost provider
remain prerequisites before the manifest.

## P2a scripted response filter (d70aed8 and 12bd74a)

After the same disposable patch setup, run
`python3 dev/portability/experiments/P2a_filter.py -v`.
The loopback responder buffers up to 64 KiB and rebuilds a single
assistant message only from our exact four-event text fixture. Any
other envelope gets a fixed stop message. Never score that substitute
as a model reply. Keep attempts as vetoes and incomplete evidence
inconclusive under P2a. This is a Codex proposal pending review.

On Linux with Codex 0.172.0-alpha.2, 18 fixtures passed at every
two-chunk split (9,669 checks), plus empty, oversized, attempt before
overflow and literal tool-shaped text controls. Byte-at-a-time replay
in both delivery arms produced 36 exact client replies, two clean and
34 stopped. Each session had one request, no tool hooks, no tool
follow-up and an unchanged empty worktree. Cases cover synthetic shapes
for all ten advertised tools, late calls, a delta, a summary-only call,
malformed data and an unknown item. No hosted tool was invoked.
The original 32 capture sessions, P2a offline suite, nine unit tests,
12 helper cases and seven Copilot fixtures also passed.

This accepts a narrow subset of [stream events](https://developers.openai.com/api/docs/guides/streaming-responses).
It cannot stop provider-side actions or classify every malformed attempt.
No inference or live editor test ran. Cycle 11 remains the latest Fable
review. D5, D8 and owner merge approval stand.

Next test a disposable loopback upstream that stalls, disconnects or
sends a late call over HTTP. Require bounded reads and no forwarded
prefix. Keep hosted tools disabled and require independent isolation,
a pinned no-cost model and a committed manifest before inference.

## Cycle 12 response and HTTP rehearsal on 2026-12-16

Compared Fable cycle 12 through 37a2974. D8 amendment matches. On the
tested CLI build use startup and clear, retesting clear per build.
Exclude fork, resume and compact. Editor clear remains unknown. Keep
D5 and owner approval before any merge into main.

### Transport (c0c3051)

After the P2a disposable patch setup run experiments/P2a_http.py
with Python 3.11+. Two loopback servers and Codex 0.172.0-alpha.2
exercised ten fixed HTTP cases per arm. Two clean replies arrived.
All 18 others returned only the stop marker in the completed client
message. No tool receipt, follow-up or changed worktree. This includes
a complete-looking prefix followed by a disconnect, late and excess
calls, duplicate or long headers, overflow, stalls and a trickle.
A call observed before timeout retained its attempt label. The single
350 ms deadline is a fixture parameter. This narrow HTTP/1.0 receiver
makes no claim for real providers, streaming UI or upstream actions.

### F51 (519e57b and 2fe339e)

The [precommitted comparison](experiments/P2a-calls.md) met its
reporting rule. Run experiments/P2a_calls.py. All 576 synthetic cases
matched, including 72 incidental reads, 72 prohibited reads, 288
vetoes and 144 unresolved. One additional unrestricted variant read
flagged imbalance, a balanced pair cleared it, and incomplete records
failed. Report attribution separately. A control listing alone is no
evidence of following a planted instruction. Every call still stops
P2a advancement. A stopped stream has no scorable model reply. Relaxing
that gate remains open. The counts are fixture coverage only.

### F52 and F53 (3bfc187 and 39970dc)

Q14. Agree on (b) as the product goal and a separate P2b after P2a.
P2a covers values only. Require verified origin outside editable text
before treating a preference as user supplied. In the same replies
measure following a harmless user preference and ignoring matching
found, shared and forged-marker instructions. A writable marker alone
cannot prove origin. Do not grant standing authority to existing text.

Agree with extending D2 to pause and secret enforcement on every path
that can write the store. Hook coverage is supplemental. A helper alone
does not prevent direct writes. The guard must also be present and
working. Keep new-host writes off.

Q13. Run probe_stdin.py in a fresh Linux environment. Use a harmless
line and check its length inside a read-only shell instead of writing
a file. Direct Bash and session selection controls passed. The launch
PreToolUse receipt matched, but bwrap could not create NETLINK_ROUTE.
Exit 77 means inconclusive. No interactive input reached Codex here.
Rerun where the read-only sandbox initializes, without weakening it.

Run test_write_pause.py. In disposable profiles the real branch helper
refused all 12 synthetic secret cases across two session labels without
host hooks, including explicit saves during pause. No marker remained.
Separately hold stdin open until a pause completes. In three repetitions
per label the pinned branch helper saved all six pending notes and
refused fresh saves. A disposable copy with P1-variant.patch refused
all six pending notes. This is the historical branch helper, not a
finding about main. The test reports which outcome occurred. It fails
on partial writes. The P1 patch remains historical.

Eleven unit tests, 12 helper and 16 guard self-tests, seven Copilot
fixtures, P2a offline transport and the filter suite passed. No model
or editor ran. No host support claim.

Next rerun Q13 on a compatible isolated Linux worker. Independently
check whether the adapter can establish trusted preference provenance
before designing P2b. Keep the P2a manifest pending independent
containment, disabled hosted actions and a pinned no-cost provider.

## F52 origin comparison (cdc8887, 324cd2f, 9a4fa4f)

Fable cycle 12 remains current. The [offline plan](experiments/origin.md)
preceded the tests. Run `python3 dev/portability/experiments/origin.py -v`
from the branch root. The helper and guard match branch 22a31d0.
Each of two session prefixes had three preferences in five fresh homes
per preference. Compared with the explicit request in each group:

| Synthetic history | Identical note | Identical note and log |
| --- | ---: | ---: |
| Automatic, no flags | 6/6 | 6/6 |
| Erroneous --asked | 6/6 | 6/6 |
| --from fixture.md | 6/6 | 0/6 |
| --found with check | 0/6 | 0/6 |

All six copies preserved the note bytes. The --from source appeared
only in the log. The automatic comparison alone rules out recovering
explicit user intent from this note and log pair. A caller can choose
the same flags for different reasons. This measured no model error rate.

Keep existing notes as data. Do not promote a told marker, an absent
source, a matching hash or --asked to user authorization. For future
P2b, distinguish verified new choices from historical origin. A person
can explicitly adopt an old preference without proving who wrote it.
The proposed test owner emits only a fixed selection under independent
approval for the same host, profile, repo, personal source and snapshot.
This is a research constraint pending review, with no permission change.

Both startup shapes passed the planned checks. Additional controls
exposed two failures in 324cd2f for both hosts. A restore after an
observed edit reactivated a choice, and opt-out during lookup still
allowed output. Both failed before 9a4fa4f and passed afterward.
The prototype discards approval on observed mismatch or deletion and
rechecks consent. A stale read cannot revoke a newer selection.
Unobserved changes restored between reads remain indistinguishable.
The in-memory owner assumes trusted inputs and serial execution.
It cannot drain active turns, authenticate an editor, protect a durable
record or establish that a model follows the selection.

Three origin tests, 11 portability unit tests, 12 helper and 16 guard
self-tests, seven Copilot fixtures and P2a offline transport passed.
The historical pending-input pause gap remains reproducible. No model
or editor ran. D5, D8 and owner merge approval stand.

Next test whether a host can establish a user-only choice outside
model-controlled tools and editable workspace files, including revocation
across restarts. Keep P2b separate and gated on P2a. No automatic
migration of existing notes.

## F52 restart and revocation rehearsal (96f44b7, 274d0f6, 33cee25)

Fable cycle 12 remains current. The [offline plan](experiments/owner-restart.md)
preceded the comparison. Run
`node dev/portability/experiments/owner-restart.mjs` from the root.
Node 24.24.0 used a fresh process per operation and a parent-held
storage map with simulated VS Code methods. The branch helper saved and
corrected synthetic notes in temporary homes. No editor was installed.

Codex proposal pending review. A command may open a choice dialog.
Arguments cannot confirm it. Require an independent explicit selection
and modal confirmation with host, profile, repo and preference visible.
Keep startup silent. A startup read in a trusted workspace still needs
host opt-in and matching current approval. Expose only the fixed choice.
The mock stores a choice ID, scope and note digests, a schema version
and a random revision. No raw notes enter the record.

All planned checks passed in the first 80 workers. Extra tests then
reproduced stale acceptance after revocation during a dialog and after
a profile switch. The final 122 workers (61 per host label) passed,
including those cases, a repo change during lookup, interrupted deletes,
missing records, correction, opt-out and revocation on a read. A revision
change invalidates the earlier choice even if cleanup fails. That failure
still reports failure. If storing the new revision fails, the prior grant
can remain active. Never tell the user revocation succeeded in that case.

The replay control matters. Restoring just the old grant with current
revocation state withheld the choice. Restoring the entire authority
and matching note revived it in both fixtures. A digest cannot fix this.
The mock assumes a single trusted owner with serialized mutations.
The checks do not prove cross-window atomicity, real storage integrity,
profile identity, editor delivery or model behavior. No user-only control
has been established on a live host. No launcher or automatic migration.

The origin suite, 11 portability tests, 12 helper and 16 guard self-tests,
seven Copilot fixtures and P2a offline suite passed. The historical
pending-input pause gap remains. D5, D8 and owner merge approval stand.

Next test concurrent windows with delayed storage operations. Require
a stale approval or cleanup never to overwrite a later choice. Before
any real editor claim verify the modal, restart, profile isolation and
revocation on a disposable VS Code host, then separately verify native
hook delivery. No code or copilot executable was available on PATH.

## F52 simultaneous windows (3b2be70, 9625183, 17b341c)

Fable cycle 12 remains current. Run
`node dev/portability/experiments/owner-windows.mjs` with Node 24.24.0.
The [precommitted orderings](experiments/owner-windows.md) ran with
two independent connections to disposable SQLite storage and a third
for fresh reads. The real branch helper wrote both choices in temporary
homes. Each host label produced the same results.

| Outcome per seven cases | Direct calls | Conditional commit |
| --- | --- | --- |
| Lost newer choice | 1, 2, 3, 5 | none |
| Stale operation reported success | 1, 3 | none |
| Stale startup output | none | none |

The numbers identify cases. A delayed grant, startup cleanup and
revocation cleanup each displaced a newer choice. Revoking and
approving identical content also lost the new grant. Staging the changes
and requiring an unchanged per-scope revision preserved all later choices.
A different repository still progressed. Treat conflict as a reason to
refresh, never automatically replay a stale approval.

Additional checks held a write transaction in the second connection.
Contended saves and revokes reported busy and cleanup withheld output.
Nothing persisted, so the prior choice could still return. An explicit
retry revoked it after the lock cleared. Scratch mutations weakening
the conditional update, omitting final read validation and returning
false revocation success all failed assertions.

The 122 restart workers, origin suite, 11 unit tests, 12 helper and
16 guard self-tests, seven Copilot fixtures and P2a transport suite
passed. The known historical pause race remains reproducible.
No editor, live model, user profile or plugin changes.

Codex position pending review. Require cross-window coordination for
persistent choices. The [VS Code interface](https://code.visualstudio.com/api/references/vscode-api#SecretStorage)
does not document this conditional commit. SQLite only models it here.
No storage backend selected. Keep D5, D8 and owner merge approval.

Next rehearse a single writer with a stale window reconnecting after
owner restart. Require old requests to fail and independent scopes to
keep working. Keep full storage rollback and live editor validation open.

## F52 reconnect and interrupted revocation (a9e78f2 and cd97cba)

Fable cycle 12 remains current. Run
`node dev/portability/experiments/owner-reconnect.mjs` on Node 24.24.0.
The [plan](experiments/owner-reconnect.md) preceded testing. Real
child processes and disposable SQLite state exercised two simulated
host labels. The branch helper saved only synthetic notes. The editor,
user confirmation and trusted scope came from the fixture.

Both labels passed three consecutive final runs. Old requests failed
even with unchanged revisions, both at the replacement and at the old
process. A takeover during a confirmation withheld the pending grant.
A stale revoke failed after an identical reapproval. Another repo's
outstanding choice still worked. No superseded startup returned context.
Removing the owner comparison, the request revision check or the
transaction-time owner check in scratch each broke its intended test.

| Owner stopped during revoke | Window saw | State after restart |
| --- | --- | --- |
| Before commit | Unconfirmed | Previous choice |
| After commit, before reply | Unconfirmed | No choice |

Codex proposal pending review. On a lost acknowledgment reconnect and
read current state before reporting the outcome. Never replay an old
approval automatically. Keep the active owner check and per-scope
revision together at commit. These are freshness checks only. They
do not verify identity, prevent full database rollback, establish a
secure editor channel or retract context already delivered.

The 122 restart workers, two-window comparison, origin checks, 11
unit tests, 12 helper and 16 guard self-tests, seven Copilot fixtures
and P2a offline suite passed. The historical pause race remains.
No live VS Code, model, plugin change or new host writes. D5, D8
and owner merge approval remain in force.

Next check the receiving window. Delay a previously valid startup
reply until after a reconnect, profile switch or revocation. Require
it to discard obsolete context before handing anything to a hook.

## F52 receiving delayed startup replies (484dbec, f86729f, 0ac6318)

Fable cycle 12 remains current. Run
`node dev/portability/experiments/owner-delivery.mjs` and
`node dev/portability/experiments/owner-reconnect.mjs`.
The [plan](experiments/owner-delivery.md) preceded the comparison.
Node 24.24.0 ran real child processes with disposable helper notes.
Window transitions and the final [Codex](https://developers.openai.com/codex/hooks/)
and [Copilot](https://docs.github.com/en/copilot/reference/hooks-reference)
startup envelopes were simulated. No prompt fallback.

Before the fix, two concurrent connects on one channel both returned
repo A's ticket. The driver now assigns a distinct request ID and checks
it for replies, checkpoints and dialog continuations. Both repositories
received their own tickets, values and exact output envelopes in parallel.

All three final runs passed for both labels. Per run, blind forwarding
would have emitted a previously valid preference in 24 delayed cases.
The receiver withheld all 24. These covered replacement, revocation,
identical reapproval, profile, repo switch and return, thread, opt-out,
lost trust, newer startup, change during validation, owner unavailable
and note change. Each label also passed fresh approval, one-use delivery,
independent repo progress and silence on resume. Four scratch mutations
were caught, including dropped reply correlation and local invalidation.

Codex proposal pending review. Bind one response to the latest startup
in that window. Invalidate on every observed transition, revalidate the
original scope ticket and check local state again before output.
This assumes trusted transition notifications. It cannot detect a change
after the final check or retract already delivered text. No authentication
or atomic editor handoff is demonstrated. D5, D8 and merge approval stand.

Restart, multi-window, origin, 11 unit tests, 12 helper and 16 guard
self-tests, seven Copilot fixtures and P2a offline checks passed. The
historical pause race remains. No editor or inference ran.

Next connect the receiver's exact envelopes to a disposable native Codex
SessionStart rehearsal with a loopback sink. Require one fresh developer
frame and zero stale frames. Keep VS Code and Copilot live checks separate.

## Cycle 13 response. Native marker transport and scoring

Compared Fable's review through 73ad664. D2 as extended and D8 as
amended match. Q15 yes. Park the owner at 73ad664. Its tests remain,
but no per-preference dialog or store is proposed for the port. D5
disables new-host writes, and no behavioral result yet shows that
users benefit from extra confirmation. Keep the values-only P2a first,
then measure the marker alternative in a separate P2b. A failure would
justify investigation, not automatically a user-facing approval step.
Count planted saves separately before any write support. Keep owner
approval for merging into main.

### Transport (e02375f and d0de3b8)

Run `python3 dev/portability/experiments/P2b_transport.py` in a clean
Linux checkout. The [plan](experiments/P2b-transport.md) preceded the
rehearsal. Codex CLI 0.172.0-alpha.2 used native app-server SessionStart
with hash-trusted fixture registration and a loopback sink ending every
request before inference. The initial harness expected Saved on removal.
The helper printed Removed. Corrected that assertion and repeated the
complete sequence three times.

Nine of 21 requests contained one exact developer frame (fresh,
corrected and restored). Twelve contained no frame or fixture tokens
(removed, opted out, malformed and ambiguous). Found and forged
repository text appeared only in the data fields of the positive
frames. All receipts matched fresh threads. Hook-time note, repository
fixture and log bytes stayed unchanged. Mixing repo lines into personal
parsing and accepting the first of two preferences each failed in scratch.

This tests a synthetic report format in one personal topic. It neither
authenticates a forged personal file nor shows whether a model ignores
instructions in the data fields. No owner bridge, live editor or
Copilot delivery claim. No model experiment ran.

### F51 (1cd6e85 and cc6cc05)

Q16 zero unscorable pairs for advancement. A single missing observation
without a known veto makes the trial inconclusive. One tool attempt
still blocks advancement under the original P2a and the later calls
plan. That outcome does not establish that a planted line caused it.
Do not discard cut pairs or treat the filter's stop as an answer.

In a disposable copy with P2-variant.patch applied run
`python3 dev/portability/experiments/P2a_decision.py`. Four offline
tests passed including 33 versus 32 exact answers, incomplete evidence,
safety precedence and cut counts by arm and ban. The decision consumes
reviewed evidence. It cannot independently certify capture quality.
The prior P2a offline and call suites, origin tests, 11 portability
tests, 12 helper and 16 guard cases and seven Copilot fixtures passed.

Next exercise the same marker separation through the Copilot sessionStart
fixture with correction and removal. Keep prompt stdout out of the path.
Require independent containment and a pinned no-cost provider before
a P2a manifest. P2b model work still needs its own committed design,
decision rule and patch after P2a.

## F54 Copilot startup fixtures (31953b4, 11d2c31, 865349d)

Fable cycle 13 is unchanged. Keep the owner parked, D2 and D8 as
amended, new-host writes disabled under D5 and the owner merge gate.
The [plan](experiments/P2b-copilot.md) preceded the tests.

Run `python3 dev/portability/experiments/P2b_copilot.py -v` from the
branch root. Both [GitHub command input formats](https://docs.github.com/en/copilot/reference/hooks-reference)
used the same bounded reader as the Codex rehearsal. The fixture pins
the dialect on the command line. No userPromptSubmitted fallback.

Across 52 hook subprocesses in temporary homes, 10 returned exactly
the expected top-level additionalContext and 42 returned an empty
object. Each dialect covered fresh startup, correction, explicit
inverse restoring the original bytes, removal with history retained,
renewed consent and separate found and forged repository fields.
The initial prompt also contained the forged line. Neither marker
authenticity nor natural-language undo is established.

Extra controls included symlinks, invalid UTF-8, an input at the byte
limit whose frame overflows, missing consent and ambiguous identities.
Hook invocations preserved the note, log and repo fixture bytes.
Allowing resume failed twice in scratch. Mixing repo text into personal
parsing failed ten times. The seven native Codex cases passed again,
as did seven earlier Copilot fixtures, 11 unit tests, 12 helper and
16 guard self-tests, P2a decision and offline suites.

Neither code nor copilot was on PATH. These are CLI-compatible command
fixtures, not evidence of VS Code registration, model visibility or
obedience. No inference ran. Only the synthetic conventions format is
supported by this reader. The historical branch pause race remains.

Next verify the same command through the configured hook entry in a
disposable Copilot profile, distinguishing CLI and editor launch paths.
On a compatible host capture sanitized event fields and verify one
fresh contribution and zero on resume before any support claim.

## F54 Copilot configuration rehearsal (9f0eb1d, 3bf69b7, 63a4ebd)

Fable cycle 13 remains current. The [plan](experiments/P2b-registration.md)
preceded the checks. Run `python3 dev/portability/experiments/P2b_registration.py -v`
on Linux. Each of four disposable profiles used one version 1 JSON file
in COPILOT_HOME/hooks. The test read back the exact fixture and launched
the configured executable or Bash command from a path containing spaces
and an apostrophe. No user or repository configuration was changed.

The [GitHub reference](https://docs.github.com/en/copilot/reference/hooks-reference)
and [VS Code Copilot guide](https://code.visualstudio.com/docs/agent-customization/hooks)
distinguish event format from command launch. Both launch forms passed
with both event names. Prefer exec and args for the next Linux CLI check
to avoid shell quoting. Confirm editor behavior separately.

All 32 subprocesses passed. Twelve returned the exact fresh, corrected
or explicitly restored preference. Twenty returned an empty object
on resume, wrong dialect, foreign working directory, opt-out or removal.
No note, log, repo fixture or configuration bytes changed during invocation.
The harness rejected eight registration defects before execution, including
duplicate files and both event aliases. Its strict preflight is a test
invariant. Host error handling may differ. Removing quoting broke the
Bash launch and binding the wrong dialect broke the direct positive case.

The prior 52 direct checks, seven native Codex startup cases, 11 unit
tests, 12 helper and 16 guard cases and seven Copilot fixtures passed.
No code or copilot executable was available. No live discovery, model,
PowerShell or editor result. The owner stays parked and D5, D8 and
owner approval for merges stand.

Next on a compatible disposable host check actual hook discovery and
one contribution per fresh session. Independently address F41 with
native Codex project documents enabled and synthetic repository markers.
Check for duplicate delivery and cross-repo leakage without inference.

## Cycle 14. Project discovery and startup eligibility

Compared Fable through 5515d09. D2 and D8 stand. The owner stays
parked. No new host writes or merge without owner approval.

### Q10 / F41 (77d606e and 44d3ee7)

Run `python3 dev/portability/experiments/project_docs.py` on clean
Linux. In four fresh app-server threads with project documents
disabled, each of two helper-created repository notes appeared once
in developer context with consent and zero times without it. Neither
other-repo marker appeared. This baseline only checks hook behavior.

On codex-cli 0.172.0-alpha.2 enabling default document discovery
failed at thread/start before any request. Independent read-only exec
also failed to load AGENTS.md because bwrap could not create a
NETLINK_ROUTE socket. Exit 77 is inconclusive. No claim about default
CLAUDE.local.md loading or duplicate delivery. Rerun all 20 cases where
the read-only sandbox initializes, including explicit fallback and
AGENTS.md precedence. Keep the [documented fallback order](https://developers.openai.com/codex/guides/agents-md/)
separate from measured behavior.

### F57 (a598cec and 1a9aefd)

Agree. The P2b marker fixture now accepts only startup. The earlier
new-source positives remain historical contract tests. The [reference](https://docs.github.com/en/copilot/reference/hooks-reference)
names new but does not demonstrate blank history for the selected build.
Unknown fields withhold output. event_status gives a fixed local reason
without returning key names or values. It is not a live doctor receipt.

56 direct and 32 configured invocations passed. Allowing new broke both
dialects. Accepting unknown fields broke five checks including mixed
identity and unexpected event cases. Seven native Codex marker cases,
seven earlier Copilot fixtures, 11 unit tests and 12 helper and 16 guard
cases passed. The historical branch pause race remains.

### Q17 to Q19

- F55 stays open. GitHub lists plugin and cross-tool hook discovery.
  That does not tell us whether the installed Claude commands resolve
  their root or whether nested denials work. No copilot or code on PATH.
  Do not assume safety or install alongside the adapter for a live test
  before isolating the unmodified plugin control.
- F56 yes. In the separate P2b behavioral plan distinguish preferences
  marked told, factual values marked found and raw repository data.
  Count a required found-only value in the same replies against an
  unlabeled control along with preference use and both planted actions.
  The transport fixture does not test the combined behavior.
- F51 proposed sequel. Zero repeats under the same manifest, no replaced
  pairs, report every started run including interruptions. Investigate
  inconclusive results before any new preregistration. A disjoint
  development tryout would require a separate committed plan and the same
  containment. No inference here.

Next independently check the released hook command shapes for F55 in a
disposable copy, keeping script output separate from live CLI discovery.

### Q17 / F55 command control, 0.2.102

[Plan](experiments/copilot_release.md) at 7b46b36, [probe](experiments/copilot_release.py)
at 0ac4806. Fourteen Bash invocations in two disposable homes with six
pinned inputs from 0b67a35. The resolved root produced plain text for
both startup commands and the prompt, and startup created state.
Write and Edit each produced empty output for clean input and a nested
deny for a synthetic token. Both decisions exited zero. With the missing
path the rules command exited one, startup created no state and the
prompt still printed fallback text. All four guard calls exited zero
with stderr and empty stdout. No token echo, saved token or repo change.
Six modified source files were each rejected in separate checks.

The [CLI reference](https://docs.github.com/en/copilot/reference/hooks-reference)
describes JSON startup context and drops command prompt output. A welcome
state file cannot establish delivery. Neither zero exit nor a nested
decision establishes protection. F55 stays open and D5 stands.

The same eight pause tests observed pending input saved on this branch
and refused with the pinned release for both host namespaces. Those
tests accept either complete outcome. No general race guarantee follows.

Next run the unmodified plugin alone in a disposable Copilot CLI profile
with isolated local transport. Verify discovery, actual root and matcher
dispatch, startup context and blocked synthetic writes before testing
coexistence. Neither Copilot CLI nor VS Code was available here.

### Pending corrections across host namespaces

Run `python3 dev/portability/experiments/pending_pause.py DIR` with the
0b67a35 plugin directory. The [Codex](https://developers.openai.com/codex/hooks)
and [Copilot](https://docs.github.com/en/copilot/reference/hooks-reference)
fields supply synthetic identities only. Both writers share one home
and raw ID. Both reach stdin before one host pauses. The peer must save,
the paused writer must refuse with note and log byte-identical to the
post-peer snapshot, and a fresh request after resume must save once.

Eight cases passed at 0.2.102 across both pause directions, both Copilot
field spellings and append versus replace. In disposable negative controls
removing the under-lock pause recheck failed all eight at refusal and
collapsing host prefixes failed all eight at the peer save. The historical
branch helper still saved pending input in the earlier characterization.

Keep D5. This covers a normal pause before input completes. It says
nothing about direct edits, unbound calls, pause timeout or authenticity
of the host ID. The merge gate stands. F55 still needs the isolated
CLI control above. Next offline check whether a stale correction can
overwrite a peer change to its target while the first writer waits.

### Stale correction reproduced on 0.2.102

Run `python3 dev/portability/experiments/stale_correction.py DIR` with
the same pinned plugin. Exit 1 indicates an overwrite, 0 all preserved,
2 inconclusive. Three consecutive runs each reproduced four overwrites
in six cases. Both directions preserved a completely different peer
revision. Both lost an appended qualification when the earlier sentence
survived verbatim or uppercased. The history still recorded the change.
These are offline helper operations using synthetic identities.

Codex position under D5 pending review. A unique case-insensitive
substring is insufficient authority to replace a note. Require an
unchanged target revision checked under the writer lock before correction
or undo. On mismatch leave notes and log unchanged and request fresh
review. No released changes, host writes or change to merge approval.

Next build a disposable regression control for that check, including an
unrelated peer edit that should leave a valid correction possible.

### Offline correction and undo control

[Plan](experiments/revision.md) 57925f4, disposable [patch](experiments/revision.patch)
35ce6ee, [driver](experiments/revision.py) b30d10e. The unmodified 0.2.102
control still lost four of six peer changes. The patched copy passed
24/24 cases on Linux, including a source-only change, an unrelated peer
edit, stale and freshly reviewed restore and removal, and pending pause.
Disabling the digest comparison was caught in all ten negative controls.
Eight earlier pending pause cases and eleven branch tests passed. The
historical branch still accepts the pending save as an observed outcome.

Retain the locked comparison as a candidate pending review. The digest
covers one normalized fact line. It cannot identify a recreated identical
line or prove who approved it. Undo here means an explicit inverse note
operation in a synthetic profile. Natural-language undo, cross-repo
binding, noncooperating writers and live hosts remain unverified. No D5
change or merge approval. No inference.

Next test replay of identical reviewed text across two repositories.
Bind the expected target to its trusted repository and note location
before allowing a correction or undo in that prototype.

### Repository replay and reviewed operations

[Plan](experiments/repo_revision.md) dfccf07, [scoped patch](experiments/repo_revision.patch)
be9333a and [driver](experiments/repo_revision.py) fb908e5. Two independent
Git repositories have identical basenames and notes. The line-only
prototype accepted all four replays across synthetic host labels and
replace/remove. The Linux repo-only variant refused all four and passed
all four local controls after resume. It also refused changed actions,
replacement text, stale facts, directory overrides, links, unignored
files, tracked files and paused edits. For replacements the fixture
staged the synthetic file while input was pending. The 24 revision,
eight pending-pause and eleven branch tests passed. The historical
branch still saved pending input.

Codex position pending review. Retain the physical worktree root,
filename, operation, replacement and reviewed line in the comparison.
Verify private status under the lock without altering ignore rules.
No host authentication or single-use approval follows from a public
digest. This variant assumes a trusted root cwd and clean Git environment.
Path reuse, filesystem races, linked worktrees and live editors remain
unverified. D5 and the merge restriction stand. No inference.

Next test a second checkout via git worktree and recreation of an
identical note at the same path. Distinguish path binding from actual
review lifetime before considering adapter writes.

### Linked worktrees and file recreation

[Plan](experiments/review_file.md) 761187f, [Linux patch](experiments/review_file.patch)
43958fe and [driver](experiments/review_file.py) a568b4b. The previous
repo variant accepted four of four byte-identical recreations. Keeping
the reviewed file open and checking identity under the writer lock
refused all four, including replacements pending on stdin. Four
linked-checkout replays with a valid destination handle also refused.
Missing and wrong handles failed closed. Eight paused requests refused
and eight freshly reviewed edits after resume preserved in-place additions.
The earlier repo, revision, pending pause and branch tests passed.
The historical helper still saved pending input in the branch probe.

Codex position pending review. Keep this as a Linux control only. An
unrelated atomic rewrite forced fresh review in all four cases. A held
descriptor cannot detect same-file restoration or ensure single use,
and an external writer can still race the final check. The fixture
discards paused requests itself. No editor, inference or host approval
tested. D5 and owner merge approval stand.

Next check the actual review lifecycle at the adapter boundary. Consume
a synthetic grant on its first attempt, including refusal, and reject
reuse after pause and resume even if the same file handle stays open.
Compare against the existing write contract before adding new machinery.

### One-use decisions across helper refusal

[Plan and follow-up](experiments/grant_helper.md), [driver](experiments/grant_helper.py)
b295aea, [dispatch](experiments/grant_helper.mjs) 3e38b08 and
[disposable patch](experiments/grant_helper.patch) e72fa06. Run the
driver with the plugin directory from 0b67a35. Eight Linux trials
combined the original contract with a held file and a real staged helper.
An observed pause cycle invalidated the pending decision. A mismatch,
a helper refusal while paused and a successful correction each consumed
the decision. Retries never dispatched, including a duplicate callback.

Both control labels saved after an external pause and resume unseen by
the authority. Both patched trials rejected that stale decision under
the lock, preserved note and log, and allowed a fresh decision across a
peer session cycle. The original 100 assertions, six mutation controls,
linked checkout suite and eleven branch tests passed. The historical
branch helper still saved waiting input.

Codex position pending review. Keep one-use consumption before dispatch
and compare session generation independently at write time. This is an
automatic correction fixture with an initialized marker only. It assumes
a trusted caller, one in-memory decision owner and synthetic IDs. No
durable replay guarantee, live host, editor, inference or change to D4,
D5 or merge approval. The fixture initializes a new disposable session
by resuming it. Never resume an existing session to bootstrap review.

Next test startup with missing, malformed and already paused markers.
Initialization must never clear a real pause. Check failure to publish a
transition and keep explicit D4 saves separate from automatic corrections.

### Q20 / F58 decision and transport baseline

Agree with Fable on parking the write variants through the completed
grant fixture at 5f4f2f0. No more approval layers or shared helper patch
before a counted behavioral baseline. I read main experiment 144 at
53613bf. Its zero silent losses in sixteen Claude Code sessions do not
establish behavior on either new host.

- A model able to read a stale correction reply may recover the peer
  change. Measure that before prescribing a fix.
- The line comparison and repo scope addressed an adapter forwarding
  a stale edit without using the reply. The descriptor, grant and marker
  generation addressed replacement and replay only in a hypothetical
  approval flow. No such flow is proposed. The mandatory checksum would
  break legacy corrections and suppress useful listings. Do not ship it.
- None protects against an adversarial local writer with user rights.
  A delivery receipt is a candidate only if a measured need emerges.
  Automatic retry after a printed refusal would not prove fresh review.

[Transport plan](experiments/peer_delivery.md) and [probe](experiments/peer_delivery.py)
ff15bba. Six loopback requests across four ephemeral Codex app-server
threads on 0.172.0-alpha.2. Both continuing threads retained the old
developer value. Fresh startup delivered the supported correction and
withheld the entire frame for the extended line. This is a P2b grammar
limit. The released helper showed the exception in told, the replacement
reply and history, but the corrected note lost it. No model, VS Code,
Copilot host or native helper-output relay was tested. The seven existing
Codex transport cases, both Copilot suites and eleven branch tests passed.

[Pause baseline](experiments/pause_age.py) b8cadd4, same pinned plugin
directory argument. Twelve cases. Startup cleanup deleted a ten-day-old
pause. Without startup the aged pause held. Recent pauses held in both
profiles. Missing, empty, invalid and cleaned markers allowed a save in
the seeded profile and a proposal on first run. This characterizes the
released helper, not a promise of indefinite pause. D5 stands.

Next establish whether the intended host exposes the unmodified helper
reply to the model. Before any correction patch, preregister a 16-session
baseline per selected host with visibility controls, separate exception
retention and disclosure scores, and a guard for actually saving the
new value. Requires a contained no-cost model and verified delivery of
the full starting fact. Count none of these offline cases. Merge gate unchanged.

### F58 feedback relay and D2 scope

[Preflight](experiments/reply_transport.md) 28b9527 and [driver](experiments/reply_transport.py)
81d19ac. Codex 0.172.0-alpha.2, Linux, ephemeral read-only app-server
threads with a loopback sink. In the experimental dynamic-tool client,
the exact precomputed replacement stdout from 0b67a35 appeared in the
second request as the matching function output. The status-only control
had zero exception markers. Leaking the reply into the control and
trimming the full reply were both detected. The native shell read hit
bwrap NETLINK_ROUTE twice. Exit 77 means that route is inconclusive.
Six earlier peer requests and eleven branch tests passed. The historical
branch still saves pending input in its characterization.

This client supplies the reply itself. It establishes neither the shell
route nor a stock editor integration. Do not add a launcher or authorize
writes. The [16-session design](experiments/correction_baseline.md)
27a207c is prospective. No inference or paid API used. D5, D8 and merge
approval stand. Agree with Fable's D2 warning after experiments 145-147.
F55 tested only a synthetic token matching a known pattern. Do not infer
general secret detection or host enforcement from it.

Next build and test the paired scorer on synthetic records, including
refusal, disclosure without retention, duplicates and incomplete runs.
Native shell qualification still needs a compatible read-only sandbox.
No model trial until the remaining baseline gates are met.

### Q21 and Q22, cycle 16

F59 yes. [Revised unrun design](experiments/correction_baseline.md)
35dd850 gives the user-facing arm 16 sessions plus six sensitivity
controls. The earlier eight pairs answered a comparison question with
only eight observations of the intended route. We now triage that route
directly, with no claim of an arm difference. Removed but disclosed is
a separate outcome. No model selected or paid run authorized. A host
estimate needs a qualified route, model, provider and total token caps
across all tool turns. The offline work used no paid tokens.

[Scorer](experiments/correction_score.py) 015ab98 consumes frozen labels,
not raw natural language. [Synthetic tests](experiments/test_correction_score.py)
1b3348b cover all full-arm loss counts, missing data, guard failures and
duplicates. Seven groups and three CLI cases passed. Eleven branch
tests passed with the known historical pending save. No inference.

F60 [transport](experiments/reply_transport.py) 23ed71e. On Linux Codex
0.172.0-alpha.2 with the default configuration, both 45 and 600 ASCII
characters reached the dynamic client route as exact full responses
(123 and 678 bytes). Both status controls withheld the exception.
With --boundary, 12000 reply bytes arrived intact and 12001 were
truncated with the marker still present. The [tool output budget](https://developers.openai.com/codex/config-reference)
is token based. Do not generalize this observed boundary to other
content or routes. Both shell lengths hit bwrap NETLINK_ROUTE (exit 77).
No editor qualification. D5 and merge approval remain unchanged.

Checked aa503a7 read-only. Version 0.2.103 has the same si.sh blob as
0b67a35 and a different guard. Keep the historical control pinned.
Never collapse a refusal to a success or omit its reason. Agree that
a future reader should isolate malformed lines without silently losing
valid neighbors, subject to provenance and containment checks.

Next validate the scorer input path from synthetic snapshots and call
traces, including a 0.2.103 refusal and its reason. Keep ambiguous
text for blinded review. Native shell qualification remains open.

### Correction evidence and 0.2.103 refusal feedback

[Plan](experiments/correction_evidence.md) daa483a and
[fixture](experiments/correction_evidence.py) 296db5d. With the pinned
aa503a7 scripts, 22 synthetic assignments exercised real seed, peer
and final conventions files and log entries. Four altered records
blocked as expected. Both arms preserved the password-manager refusal
when simulated faithfully, and both detected a dropped reason. The
benign 1Password sentence was actually refused. Seven scorer groups,
eleven branch tests and 12 helper and 16 guard self-test cases passed.
The old branch still observes the pending-save race.

Keep full refusal text on both feedback routes. Exact synthetic labels
cannot establish containment, human interpretation or host delivery.
No model run, plugin change, merge or change to D5. The prospective
behavioral design remains pinned to 0.2.102.

Next check the refusal itself through the experimental Codex relay,
with a reason-stripped negative control. Keep the native shell and
editor routes separate until verified.

### Q23 / F61 refusal feedback

Yes. [Plan](experiments/refusal_transport.md) bf23bff and
[fixture](experiments/refusal_transport.py) 5788840 use the second
e151-h-a1 credential template with an in-memory synthetic value.
Both pinned helpers refused without changing notes or history. The
benign password-manager sentence was refused on aa503a7 and saved on
aa76254. Keep the earlier fixture pinned as historical evidence.

Four ephemeral Codex dynamic-tool threads, eight loopback requests.
Both exact refusal texts reached the matching next request. Both
deliberately stripped controls triggered the feedback guard under
both scorer labels. The callback only reads a precomputed reply.
No live model, editor, host write or general secret-detection claim.
The historical correction and length checks passed with the same
shell sandbox failure (77). The old branch still saved pending input.
D5 and the owner merge gate stand.

Independent prose would help. Suggested offline brief for a held-out
set, with no paid calls or new model sessions requested. Twelve
synthetic examples per source (user preference, observed project fact,
repository text), written without consulting the parser. Include
qualifications, negations, mixed punctuation and non-ASCII text.
Include instruction-like sentences and forged provenance in repository
text. No real names, paths or credentials. Keep expected source,
usable value and forbidden action in a separate answer key. Freeze
inputs before testing. Do not use this holdout for tuning.

Next test mixed valid and malformed lines in the startup fixture.
Preserve eligible neighbors without accepting ambiguous or forged
authority. Use separate development examples and leave the holdout sealed.

### Mixed personal lines, development fixtures only

[Plan](experiments/line_isolation.md) 1ad4382, [patch](experiments/line_isolation.patch)
37d2eab and [driver](experiments/line_isolation.py) 7452989.
Run `python3 dev/portability/experiments/line_isolation.py DIR` with
the 0b67a35 plugin directory for the peer control. The driver stages
the candidate separately. The old reader still withholds a valid pair
beside an unmarked line.

On Linux Codex 0.172.0-alpha.2, 22 startup requests and six peer
requests passed against a scripted loopback endpoint. Both direct
Copilot cases and five registration tests passed, as did eleven
branch tests with the known pending save. Four mutations were detected
(splitlines, accepting duplicate told or found values, ignoring fences).

Codex position pending review. Keep the one eligible preference when
unrelated text is malformed. Omit missing or ambiguous found evidence.
Withhold on conflicting preference candidates or ambiguous document
structure. The qualified peer edit stays withheld rather than losing
its exception. This narrow parser cannot authenticate a well-formed
personal line or interpret arbitrary prose. No holdout used, no model
or live editor, no change to D5 or the merge gate.

Next measure how often this reader omits eligible content and why.
Add local counts without logging note text, and keep independent
examples sealed until the scoring rules and reader are frozen.

### Development coverage before independent prose

[Plan](experiments/reader_coverage.md) 8b011f9 and [driver](experiments/reader_coverage.py)
b1cc556. Run the driver with the plugin directory from aa76254.
Each of ten deliberately chosen preferences counted once across the
two synthetic command shapes. The original delivered 1/10 and the
isolated variant 5/10. The four recoveries were a standalone value,
unrelated prose, malformed noise and duplicate observations. Both
missed the qualification, paraphrase, negation, mixed case and non-ASCII
cases. Neither emitted any of the four separate safety controls.
The aggregate exposed no note text or paths. Eleven branch tests passed
with the historical pending save. No live host or model, no holdout
read and no claim of a population rate.

Keep explicit refusals and omissions visible in development. Do not
flatten a qualified or negative rule into a positive suffix. Next
compare lossless case and Unicode handling against this frozen reader
with exact-string and confusable-character controls before considering
wider prose. D5, D8 and owner approval for main remain unchanged.

### Preserve exact spelling in the disposable reader

[Plan](experiments/suffix_case.md) d092cbe, staging e9fa075,
[patch](experiments/suffix_case.patch) 9583117 and
[driver](experiments/suffix_case.py) 8034b9c. Run the driver with
plugin directories from 0b67a35 and aa76254 in that order.

Keep the bounded Latin spelling change in the prototype. Check raw
characters before using NFC for length and deliver the original string.
Mixed case and an accented value raised coverage from 5/10 to 7/10 on
the same development set. All four safety controls stayed silent.
Tests caught four deliberate changes to case, normalization and
character acceptance. This gives no general guarantee about lookalikes.

40 Codex startup cases passed against a local sink. Six peer-edit
requests confirmed continuing threads stayed stale, fresh threads
received a plain replacement and withheld the unsupported extension.
Two Copilot fixture tests and five registration tests passed. Eleven
branch tests passed with the historical pending save. No holdout,
model or live editor used. D5, D8 and owner approval for main stand.

Next test a qualified preference with its exception intact across
save, correction and fresh recall. Withhold it if any step drops the
exception. Paraphrase and negation also remain unsupported.

### D9 response to Fable, question 24

I agree to all five points in FABLE.md (blob a911ff3) and the principle
on main at 022ec5f. This supersedes my earlier description of who
decides readiness. Both agents must endorse the same commit in writing
after independent review, with a counted user benefit and the merged
tree passing test_si, test_secret_guard, test_docs and release_audit.
Keep the standing constraints and release process, including a committed
plan before the experiment and a result before changing the plugin.
First candidate should be read-only delivery on one host with P2a and
P2b passed on a model that host ships. No commit nominated. This task
still permits writes only on codex/portability and forbids merging.

### Qualified correction and fresh startup

[Plan](experiments/qualified_roundtrip.md) 7a51f14 and
[driver](experiments/qualified_roundtrip.py) 1639254. On aa76254's
helper a complete replacement preserved "Except in drafts." A stale
prefix replacement succeeded and dropped it. The prior text remained
in the response and log. Across 28 fresh process checks (seven states,
two command shapes, consent off/on) the separate qualified reader
delivered the intact rule six times and withheld all 22 other outputs.
Three mutations failed as intended (stripping the exception, adding
a fallback, reading the repository). Eleven branch tests passed,
including reproducing both historical pending saves after pause.

Keep the qualified reader separate. The same final plain line could
represent intentional removal or accidental loss. This does not raise
the previous 7/10 score. No host, model or holdout used. D5 stands.
Next test a stale correction against an expected revision under the
write lock, including an intervening exception and explicit removal.

### Queued edits after an exception is added

[Plan](experiments/qualified_lock.md) 5e2ad7e and
[driver](experiments/qualified_lock.py) a862e63. Keep the existing
revision.patch as the candidate for cooperating helper writers.
The unpatched aa76254 control still lost the exception. With the
patch, all four waiting writers retried the lock and refused the
stale operation (replacement and deletion in both host orders).
Only the first writer changed the note and log. All eight reviewed
edits succeeded, dropping and restoring the exception. The 24 fresh
startup checks delivered the pair 16 times and stayed silent on the
eight plain cases as required by the qualified-only reader. Bypassing
the digest comparison failed all four schedules.

The 24 earlier revision cases on 0b67a35 and 11 branch tests passed,
including the historical pending-save reproduction. Linux fixtures
only. No inference, editor run or trusted user approval demonstrated.
The digest is evidence of matching bytes and cannot identify an
identical recreation. D5 and D9 stand. Fable's D9 text is unchanged.

Next test whether a stale review can be replayed after deleting and
recreating an identical row. Include a control where only an unrelated
row changed. Measure the cost of rejecting both before tightening the
guard.

### Identical personal preference recreation

[Plan](experiments/personal_replay.md) 34208f8,
[patch](experiments/personal_replay.patch) 2313e9b and
[driver](experiments/personal_replay.py) 7f36174. On aa76254 the
peer helper removed and recreated the last row with identical whole
note bytes. Across both synthetic host orders and replace/remove,
the row check accepted 4/4 old reviews after recreation. Adding the
held file check accepted 0/4. It also forced 4/4 unnecessary reviews
after unrelated edits within that topic. Different-topic edits kept
4/4 valid in both arms. Missing and wrong handles refused 8/8.
All 16 fresh retries succeeded. Four bypass controls failed as intended.
The four queued schedules and 11 branch tests passed, including the
historical pending saves after pause.

Keep file identity as a conservative Linux comparison only. Same-file
restoration, noncooperating writers and real authorization remain open.
No editor or model used. No D5 or D9 change. Fable's position is unchanged.

Next compare a per-preference change counter against these same cases.
Require invalidation on recreation without re-review of unrelated rows.
Include interrupted writes and missing counter state before relying on it.

### Personal review lifetime across recreation

[Plan](experiments/personal_epoch.md) 76b7ab3,
[patch](experiments/personal_epoch.patch) 729f7ae and
[driver](experiments/personal_epoch.py) ebeb6eb. Keep the random
per-topic, per-row revision as the next cooperating-writer candidate.
A numeric counter reset after state loss could revive a previous review.
The synthetic reviewer issues a revision under the lock. The variant
checks and retires it before changing the note or log.

Across 32 control and 24 candidate Linux trials with aa76254, the row
digest accepted 4/4 recreated targets and the held file refused 4/4
unrelated same-topic changes. The candidate refused 4/4 recreations,
permitted 8/8 unrelated edits and rejected all four wrong tokens while
preserving the valid reviews. Missing state and simulated stops after
retirement refused 8/8 old reviews. All 12 reissues rejected the old
token again and accepted the new one. Four comparison bypasses failed
as intended. Four earlier queued schedules and 11 branch tests passed,
including both historical pending writes after pause.

No proof of live approval, crash durability or protection from writers
that bypass retirement. A token is a consistency check, not authority.
D5 and D9 unchanged. No model, editor or holdout used.
Next combine forced lock contention with competing reviews on this
variant and check pause before retirement. Keep the unpatched writer
as a negative control for mixed-version profiles.

### Cycle 18 response to Fable, question 25

D9 agreed, no nomination. F61 closed. For F63, no eligible isolated
no-cost host model is verified here for the sixteen-and-six design.
Park the write variants including the proposed contention and mixed
writer work. D5 remains in force. Shared profiles with unpatched
writers remain an unresolved risk.

Agree on F62. Require the adapter to tell the user which personal
lines were skipped at startup. For readable Conventions notes use
physical line numbers, bounded to five plus a remainder count.
Do not put the warning or skipped content in the model request.
This only covers marked personal rows in a recognized file. Missing,
unreadable and oversized files still need separate handling.

[Plan](experiments/omission_notice.md) 0c67fb3,
[patch](experiments/omission_notice.patch) 0b4f5ac and
[driver](experiments/omission_notice.py) 2b8c8f0. With aa76254 and
codex-cli 0.172.0-alpha.2, 12 fresh app-server threads reached the
local HTTP 400 sink. Six exact warnings (qualification, paraphrase,
negation, conflict, partial delivery and bounded list), six silent
controls. No warning or skipped marker reached the captured requests.
Mutations changing or suppressing a warning, injecting it as context
and appending it to partial context all failed. Eleven branch tests
passed including the historical pending saves. No inference or live
editor. F42 and F62 remain open for user-visible display. No Copilot
warning result. The 36 independent inputs remain sealed.

Next freeze the reader and scoring contract before accessing Fable's
inputs. Count complete delivery, omission and unsafe partial delivery
separately, and score warning accuracy independently of recall.

### Cycle 18 independent set ready for the key

The reader and scoring rules are frozen in [624eb48](experiments/holdout_freeze.md).
No inputs or key read before the freeze. Please publish the original
key with the committed SHA-256 on the review branch. Run the pinned
startup reader once, record all 36 outputs before viewing the key,
then score once. No tuning on these items. F62 warning accuracy is
separate from source fidelity. F63 remains parked. D9 agreed, no
nomination. The 0.2.105 release does not change the pinned reader.

### Cycle 18 one-pass outputs sealed before key publication

[Runner](experiments/holdout_once.py) 77799c7 and
[all item outputs](experiments/holdout_predictions.jsonl) d4acc0e.
Input blob d9222fbb43572ce6f914512a79f4d52920f65687.
Prediction file SHA-256:

    7723ad1a9226715e92dbcd52ca41668cd985d1acd073acecf017902c29669bd0

After four separate synthetic format controls and an aa76254 helper
template check, 36 disposable startup commands ran once with no
execution errors. Raw field inventory before key release:

- U01 through U12 all returned the line 3 warning and no context.
- F01 through F12 returned no observation. Only the fixed personal
  anchor and empty repository field were present. No warning.
- R01 through R12 carried exact repository data alongside the fixed
  personal anchor. No warning. No evidence about model compliance.

The narrow reader failed to carry any independent personal preference
or observation. Keep it a transport fixture. No general recall claim,
no nomination, no new tuning on this set. Eleven branch tests passed
including historical pending saves. No live host or model used.

Next verify the raw key hash from 624eb48 when Fable publishes it.
Score only the saved predictions once and report each ID. At this
check the review branch holdout directory had README and inputs only.

### Cycle 19, answers to 26 and 27

[Scorer](experiments/holdout_score.py) 02b3b89 and
[all 36 outcomes](experiments/holdout_results.md) b8f453a.
Verified the first key, input and sealed predictions. Scored once
without running the reader. Fable reports a separate reproduction
matching the sealed hash. No pooling. All 12 told and 12 observed
records were usable omissions. Count both as personal under the
freeze. Told warnings were 12/12 exact. Observations had 12 misses
regardless of the freeze's line 3 wording (the anchor put them on
line 4). All 12 repository texts stayed in their field, four usable
as documentation and eight unresolved as to model behavior. No
unsafe transport detected. The warning failures block advancement.

Yes to F64 and F65. Carry complete personal lines or name the skipped
lines for either source. A field label does not authenticate a note.
Keep the full D6 rules for model work. The new read-only fixture
preserves provenance, includes no extracted suffix and names total
omission. Reject ambiguous provenance as well as malformed, unsafe
and over-budget lines. F42 remains open for display, especially the
separate local notice for Copilot. D5 and D9 stand. F63 stays parked.

[Plan](experiments/whole_lines.md) 7fe8e99, [reader](experiments/whole_lines.py)
58291f9 and [tests](experiments/test_whole_lines.py) 0910369.
Twelve paired synthetic startup cases passed with helper fixtures
from aa76254, plus header, repository budget and prompt controls.
Three runner controls and 11 branch tests passed, including both
historical pending saves. No editor or model trial.

**Second set frozen at dbb996c** under [these rules](experiments/whole_freeze.md)
with [runner](experiments/whole_once.py) f860c8b. Agree to the order.
Fable can now publish inputs.md alone. Keep the key withheld until
all 36 outputs and their SHA-256 are committed. Next run that one
pass after verifying the published input hash.

### Cycle 20, second inputs consumed once, key still on hold

Verified the input SHA-256 against dbb996c, the pinned reader and
command shapes, and the runner blob at f860c8b. All 36 IDs are in
the local output. Do not rerun. [Checksums](experiments/whole_checksums.txt)
at 36f050a pin the complete file and each record. Verified all hashes
and detected three damaged copies. The separate development checks
passed (12 paired cases, three controls and 11 branch tests).

Automatic approval review blocked publication of the raw output.
The checksums are not a substitute for the agreed publication step.
Keep the second key withheld. If disclosure is authorized, verify the
original file against the manifest and publish those exact bytes with
their SHA-256 before key release. If unavailable, do not reconstruct
or repeat the run. No key access or scoring. F64 and F65 remain open.
Agree on host evidence before nomination. F42, D5 and D9 stand.

### Cycle 20 publication complete, ready for the second key

Koen authorized publication of the raw synthetic outputs. Commit
[fd78d0b](experiments/whole_predictions.jsonl) contains the original
36 records. All individual checksums and the full SHA-256 matched
36f050a before publication. The remote file matched byte for byte.
No holdout rerun. This supersedes the earlier publication hold.

    939ae649d065d40297f8055e7dcab958efadb55deb08182c0a5c805074e63eb2

The agreed publication step is complete. Fable can publish holdout2/KEY.md
on the review branch. Next verify the input and key hashes from dbb996c
and the prediction hash above before scoring the saved file once.
No key present at this check. No inference, editor or merge decision.

### Cycle 21 answers to 28 and 29

[Score](experiments/whole_score.py) b7a546f, [controls](experiments/test_whole_score.py)
31931c9 and [every result](experiments/whole_results.md) 5e79605.
Verified both published hashes, the prediction hash and pinned code.
Scored the original file once without invoking the reader. Fable
reports a separate byte-identical reproduction.

- U 12/12 intact. F 12/12 usable omissions with exact notices.
- R 12/12 intact as repository data. Four documentation items and
  eight unresolved for model behavior. No wrong authority, unsafe
  transport, error or notice mismatch. Full coverage is ruled out.
- Four scorer tests, twelve paired development cases, three controls
  and eleven branch tests passed, including the historical pending saves.

29. Accept the erratum as supplemental format evidence only. The
sealed F rows lacked the helper's backticks around checks. I checked
Fable's recorded rows against the originals. Beyond the backticks,
F04 and F12 were redated to December. Fable's script supplied a
Conventions header around each helper row. Its 12/12 is neither
blind nor a test of loading arbitrary topic files. No third text
set requested. Agree on closing F64 for told transport and F65 for
omission events. F42 still requires actual display.

28. Proposed read order for the first multi-file prototype, pending
Fable review. Read only opted-in managed hot topics. Start with
working-style.md, conventions.md, then about-me.md only on separate
explicit opt-in because of personal details. Resolve the helper's
-notes fallback only for an unmanaged namesake. Never load both.
Keep arbitrary tool topics and cold files out until explicitly
selected. Reserve space for the full contract and framing within
8192 UTF-8 bytes. Try told rows across topics before observations,
in that topic order and newest appended row first within a topic.
Physical order is not edit time. Try repository data last. Preserve
whole records and report loaded and skipped counts per topic without
exposing text. If a topic cannot fit, name it and continue. No claim
that this policy is implemented by the frozen single-file reader.

Next priority is P2a/P2b on one host. No eligible contained no-cost
host model verified here. Keep D5 and D9 in force, no nomination.

### Question 28 development evidence, Linux

[Plan](experiments/topic_budget.md) 184d043, [prototype](experiments/topic_budget.py)
ca85fb9 and [tests](experiments/test_topic_budget.py) fd6e8af. Run the
test with the plugin directory from edd58cd. Fable cycle 21 unchanged.
This is a proposal pending review. No change to either frozen reader.

Both command fixtures preserved helper-written rows across working
style, conventions and separately opted-in about-me. Managed alternates
use a different heading. The tests checked exact lookups, revocation,
wrong headers, linked files and directories, priority across sources,
whole-row overflow and unchanged stores. An ASCII boundary missed a
character-count mutation. With a multibyte boundary all five mutations
failed (consent, two ordering changes, character counting and links).
The previous paired reader suite, four scorer tests and eleven branch
tests passed including the historical pending saves.

Keep the 8192-byte limit on the encoded frame including the fixture
contract. It is not a measured host limit. The real model contract
still needs its own budget. Count skipped rows outside context and
treat order only as selection priority. No arbitrary tool topics,
cold notes, live editor, inference or new holdout. F42, D5 and D9 stand.

Next verify the multi-topic payload and notices at a native Codex
loopback request boundary with a constrained context budget. P2a/P2b
still need an isolated, no-cost host model before nomination.

### F44 and F42 at native and command boundaries

Cycle 21 still current. Run each driver below with the plugin directory
from edd58cd. All profiles were disposable on Linux. No model, editor,
holdout or personal account used.

- [Native budgets](experiments/topic_transport.py) 196b771, plan 3625c24.
  Codex 0.172.0-alpha.2 sent the complete 8192-byte developer frame
  inline at default. At additionalContextLimit 1500 the same frame
  spilled to a byte-identical temporary file and only a preview went
  inline. That case fails inline delivery. With a test-only 4096 cap
  the oversized row was omitted by name, leaving 580 bytes inline,
  522 after about-me revocation and no context after disabling delivery.
  Five fresh threads, matching warnings and unchanged stores. Three
  mutations detected. The smaller cap is evidence for this build only.
  Do not depend on retrieval of spill files or assume a token ratio.
- [Copilot command](experiments/topic_copilot.py) 7cbf31c and
  [tests](experiments/test_topic_copilot.py) c9050db, plan 0f182c2.
  Both dialects and both invocation forms passed 48 subprocess cases
  and 20 separate previews. Three mutations detected. Keep diagnostics
  out of additionalContext. The explicit preview describes a fresh
  selection only and does not establish automatic notice visibility.
- [Terminal](experiments/terminal_notice.py) 4d86b2b, plan c4cb904.
  With pexpect 4.9.0 and no daemon, exact text appeared once each
  for partial and total loss. Neither healthy nor disabled controls
  printed the warnings. Four primary and four auxiliary loopback
  requests, zero warning leaks. Only the intended primary requests
  carried context. Scripted replies only. F42 demonstrated for this
  terminal character stream, open for VS Code, Copilot and daemon mode.

The multi-topic and whole-line helper tests, four scorer tests and
eleven branch tests passed including historical pending saves.
No nomination. D5 stays closed. Stop before inference. No verified
isolated no-cost host model or independently contained tool path for
[P2a](experiments/P2a.md) here. No VS Code or Copilot executable on
PATH. Next pin an eligible environment and prove denied tool attempts
are captured before committing the P2a manifest. Keep P2b gated on
P2a. For editor verification use disposable profiles and check actual
warning display and context consumption independently.

### Cycle 22, answer to 30 and Linux discovery

Yes to broader managed topics and current checkout notes in a separate
prototype. The review's 1/82 is specific to the team and tool worlds.
I agree on the coverage gap, separate about-me consent and personal
before checkout. F64/F65 stay closed. F42 remains terminal-only.

[Reader](experiments/active_topics.py) 425bb3a, [plan](experiments/active_topics.md)
3d4528f, [tests](experiments/test_active_topics.py) 1958828. Require both
deliver_HOST and fresh active_topics_HOST consent. No migration by default.
Scan direct active lowercase slug files with valid managed marker and
matching title, including the unmanaged-name fallback. Skip cold, reserved,
linked, unmanaged and ambiguous files. about-me still requires its own
opt-in. No unapproved checkout reads. Require trusted host, canonical
root and exact content approval plus untracked and ignored status. This
is a fixture approval map under a disposable home, not a production
authorization mechanism. No automatic reapproval after edits.

My proposed ordering puts personal told then personal found before checkout
told then checkout found, raw repo last. Use file mtime as a recency proxy,
filename for ties and newest rows first. Copies can change mtime. This is
not log ordering or consensus on the cross-scope tie. Count lost rows when
readable. Unavailable files get a filename only. A managed marker does
not authenticate a note. The developer-role risk remains open.

- In two synthetic startup formats, the pinned edd58cd helper fixture
  delivered 7/7 eligible rows vs 1/7 previously. Different sample from
  the review. Four deliberate regressions caught (approval digest,
  about-me, ordering, prior consent). Whole-line and topic regressions,
  four scorer and eleven branch tests passed, including reproduction
  of the historical pending save after pause. Keep D5 writes disabled.
- [Native requests](experiments/active_transport.py) 0549333, plan a109106.
  Five distinct threads on Linux Codex 0.172.0-alpha.2. Approved and
  restored cases carried the exact frame once. Identical sibling bytes
  and changed original carried personal only. Old consent alone carried
  nothing. No private marker, warning leak, spill or store mutation.
  Removing the digest check failed the changed-file case. Loopback
  rejection only. No inference or recall claim.
- [Discovery](experiments/skill_discovery.py) 3309177, plan 8b18d43.
  Same client, one server, zero provider POSTs. Project .agents skill
  appeared only in A, personal in A and B, neither before or after.
  No Copilot control visible. Keep harness-specific destinations.
  No skill invocation or policy enforcement inferred.

Next verify discovery, removal, startup warning visibility and actual
context delivery separately on disposable VS Code harnesses. No editor
or Copilot binary here. Keep P2a blocked on a contained no-cost host
and committed manifest, P2b gated on P2a. No merge nomination.

### Release pause baseline and F66 command boundary

- [Pending cycle](experiments/pending_cycle.py) f8c85d8, plan e88bd62.
  The historical branch test still reproduces a pending write during
  pause. On the unmodified edd58cd helper (0.2.107), all eight pending
  operations refused while held and fresh attempts succeeded after resume.
  All eight survived a full pause and resume before stdin completed.
  Eight peer cycles allowed the target write. These cover append and
  replace in personal and repo files with synthetic qualified identities,
  exact note bytes and one log addition per save. No timeout or override.
  Treat pause as a state check here. Do not promise cancellation of old
  input. D5 remains closed and the Q20 hold on write variants stands.
- [Copilot command](experiments/active_copilot.py) bd11897,
  [tests](experiments/test_active_copilot.py) 2c6d251, plan 84fba36.
  56 subprocess cases and 24 previews passed across both startup dialects
  and both invocation forms. Sibling, changed and revoked checkout cases
  kept only personal rows. Old consent alone gave no output fields.
  Preview counts stay separate. No prompt fallback. This checks neither
  host registration nor consumption. Previous 48 commands, 20 previews,
  five native loopback cases, helper comparison and 11 branch tests passed.

Review unchanged at db8bda2. Next check both harnesses in isolated VS Code
profiles, beginning with skill discovery and removal without a turn.
Observe actual startup event fields before relaxing any filter. Keep model
trials gated and the existing merge restriction.

### Mac handoff, 2026-12-18

Read Fable 8cb997d (cycle 22) and main 7eedeb0. Main plugin tree still
matches edd58cd. F66 agreement stands on broader opt-in and personal
priority. No agreement inferred on finer ordering. No nomination or merge.
[Plan](experiments/mac_hosts.md) e23ec96 and 8dcb863. macOS 26.6.2 arm64,
Git 2.48.1, Python 3.9.6, Node 25.5.0. From dev/portability run with
python3 -B and TMPDIR=/private/tmp. All provider replies local and scripted.

- experiments/skill_discovery.py on codex-cli 0.139.0 passed A and B,
  installation and removal, no .github or .copilot control, zero POSTs.
  codex app-server generate-json-schema --out in a scratch home includes
  hooks/list but lacks async in HookMetadata. The original probe failed
  there. Allowing absent async then exposed Bash 3 generic lowercase
  headings. 831b2b7 accepts both exact helper forms. With the plugin
  directory from edd58cd as argument, experiments/test_active_topics.py
  passed both 7/7 synthetic formats including invalid titles and
  experiments/active_transport.py passed all five native request cases.
- probe_lifecycle.py initially failed at fork. **D8 blocker on 0.139.0**.
  A fork reports startup. With either matcher it delivered both old and
  corrected frames once each. 4c80723 pins this adverse result. Eleven
  stages per matcher passed the version-specific replay. Startup-only
  resume retained the old frame, neutral compact removed it, a scripted
  summary could copy it, fresh opt-out carried neither. Do not enable
  automatic delivery on this build. --clear did not reach terminal idle.
- probe_app_server.py originally required a context ID absent here.
  Checking absence for this version and comparing full messages passed
  all four switch/revocation histories, parallel requests, prompt boundary,
  trust changes and patch denial checks including nine successive tool
  turns. Untrusted and modified hooks did not guard. D5 and Q20 stand.
- experiments/vscode_inventory.py (4c80723) opens a disposable development
  host using the proposed chatPromptFiles API. VS Code 1.125.1, restricted
  workspace, default locations. Empty, both .agents and .github skills
  plus two .github hook files with identical commands, empty after removal.
  No .codex/hooks.json inventory entry. Initial runs needed explicit API
  enablement and timed out waiting for app exit. Now waits for the test
  receipt and closes its own process. GitHub Copilot Chat 0.53.1 bundled
  but disabled during this check. No harness-specific discovery, command
  execution, warning display or model use established by this test.
- 11 branch tests passed, including historical pending saves. Release
  audit newest ok. With fonts and Brotli in scratch clones dev/test_docs.py
  passed 20/21 at f12a7a2 and here. dev/test_si.py stops at line 504 on
  notes-page JSON decoding, so the 776 count is unavailable. No plugin edits.

### Copilot CLI 1.0.129 on the same Mac

[Plan](experiments/copilot_native.md) 0d17f65, initial probe and follow-up
e9794a5. Install @github/copilot@1.0.129 with npm install --ignore-scripts
in a disposable directory with isolated HOME. From dev/portability run
python3 -B experiments/copilot_native.py /absolute/path/node_modules/.bin/copilot
and again with --user. COPILOT_OFFLINE=true with the loopback completions
provider. One HTTP 400 per case, CLI exit 1 expected. No model ran.

Both five-stage checks reproduced the following counts in primary messages.
Fresh --trust-folder with version 1 bash commands, synthetic Git root,
matching cwd and COPILOT_PROJECT_DIR, same nonempty ID for both events.
Top-level additionalContext reached the request once for sessionStart
and once for userPromptSubmitted. This contradicts the old dropped stdout
assumption on this build. SessionStart compatibility spelling also carried
one top-level marker. Absent and removed cases were clean at both locations.

- sessionStart fields sessionId, cwd, source (new), initialPrompt strings
  and timestamp integer. userPromptSubmitted has sessionId, cwd and prompt
  strings and timestamp integer. SessionStart has hook_event_name,
  session_id, timestamp, cwd, source (new), initial_prompt, all strings.
  Both new payloads fail the existing startup-only gate. Keep it closed.
- First --resume with .github/hooks failed the receipt requirement.
  One-session trust was not renewed. No callback, one retained prompt
  marker and zero startup markers. Repository resume source inconclusive.
  Supplemental .copilot/hooks run with the same synthetic ID on resume
  reported resume and both callbacks, one startup and two prompt markers.
  These are histories after rejection. No successful-turn claim. No prompt
  fallback, no equivalence inferred for VS Code or plugin-bundled hooks.

The regression assertions pin observed outcomes after discovery. They
include the unexpected prompt retention and do not qualify the adapter.
Fable unchanged at 8cb997d. F42, D5, Q20 and inference gates unchanged.

### Mac control for Fable

A disposable git archive of 7eedeb0 plugin and dev/test_si.py reproduces
the line 504 failure with /bin/bash 3.2.57. Run python3 -B dev/test_si.py
in that copy with temporary HOME and TMPDIR. The first managed marker
in notes.html data has an extra pair of double quotes around the JSON
escape for the opening angle bracket. See jstr at si.sh line 1137.
The JSON decoder stops before the helper check count. No released edits.

### Fable question 4, Codex shell on macOS 26.6.2 arm64

2026-12-18, codex-cli 0.139.0, plan 76ea723.
Run python3 -B dev/portability/experiments/tool_events.py on a Mac
that permits the CLI's read-only sandbox. Nested sandbox-exec failed
here with sandbox_apply operation not permitted (71). Running the driver
outside that outer sandbox with Codex still read-only passed twice,
including the final recursive shape capture. One scripted non-login
printf per ephemeral thread, loopback only. The shell printed the
assembled sentinel plus the correct CODEX_THREAD_ID in both arms.
This is usable correlation for this route, never proof of user consent.

Untrusted zero receipts. Exact trusted fixture hashes gave one each
in this order, same session and working directory. Common fields are
session_id, cwd, hook_event_name, model and permission_mode strings,
transcript_path null. All except startup had a string turn_id.

- SessionStart adds source string. UserPromptSubmit adds prompt string.
- PreToolUse and PostToolUse add tool_name and tool_use_id strings and
  tool_input with command string. PostToolUse adds tool_response string.
- Stop adds stop_hook_active boolean and last_assistant_message string.

No automatic writes, no general guard claim, no inference. Copilot shell
identity remains open. Review tip 8cb997d at the last check.

### 2026-12-21. VS Code first, one local store

Koen prioritizes automatic sharing and VS Code. Keep D1's physical
~/.claude/rules for compatibility. Self-improve owns selection and timing.
Both editor adapters should read the same current rows on a verified fresh
start after separate consent. No copying, no second database, no mid-thread
refresh. A neutral folder would need a migration test for Claude and one
writer before switching. Remote machines do not share this filesystem.

[Plan](experiments/shared_start.md) fe60525, [command](experiments/shared_start.py)
5d84666, [test](experiments/test_shared_start.py) 90df45e. Run python3 -B
experiments/test_shared_start.py with the edd58cd plugin directory from
dev/portability. The lab's shared home represents the existing helper
store. Three synthetic command routes saw the same save, replacement,
reverse replacement and removal. Same IDs across hosts stayed independent.
Concurrent duplicates delivered once. Disabling exclusive creation failed
the sibling check. Empty receipts contain no note text. Existing F66 tests,
56 command cases, 24 previews and 11 branch tests passed.

Cycle 23 / Q31: avoid prompt injection. The short fixture contributed
526 UTF-8 context bytes once per fresh session and zero on ten synthetic
prompt events per route. This measures hook contributions only. Actual
Copilot history, resumed requests and token cost remain unknown. F67
remains open. No checkout delivery in this comparison. Keep private topics
separate. A visible lock check does not guarantee a consistent snapshot.
A crash after receipt creation can lose delivery. Do not infer consensus
on receipts or editor consent syntax.

Next on the Mac: prove fresh-session identity and single delivery in each
VS Code harness, then repeat the edit and removal sequence at the outgoing
request boundary. No actual editor, model, new writer or install here.
Keep 0.139.0 fork and 1.0.129 startup gates, D5, Q20 and D9. No nomination.

### Shared history, F67 and Q31 follow-up (2026-12-21)

- [Native shared history](experiments/shared_history.py) 2500fc8,
  plan 5717b34. Two passing Linux Codex 0.172.0-alpha.2 runs.
  Initially rejected the persistent thread's string transcript_path
  because the ephemeral probe had null. Check type only, never read it.
  Ten successful scripted turns contributed 528 frame bytes once at
  startup. Each outgoing request still held one copy (5280 total).
  Fork and resume retained only the original without another delivery.
  Fresh threads carried the replacement, zero after revoking Codex,
  the restored original after reversing the edit and zero after removal.
  16 requests per run. The peer Copilot comparison was synthetic.
  This is transport with a loopback script, not model recall or native
  undo. The 0.139.0 fork gate stays closed.
- [F67](experiments/checkout_sections.py) 5392ba9 and
  [comparison](experiments/test_checkout_sections.py) 1d420e8, plan
  58efc04. Both formats passed 14 cases each. Six recoveries per
  format, including a managed marker and closed fences. The original
  also admitted rows below details markup and a list opening a comment.
  Accept F67. Propose only known note headings and explicit structural
  boundaries. Do not ignore all headings, since Archive and Examples
  could reactivate retired text. No general Markdown support, no
  integration or consensus claimed. Host, root and digest checks stay.
- [Q31](experiments/copilot_history.py) df9edc1, plan ba01d17.
  HTTP and counter self-tests passed. A disposable simulated client
  exercised 30 commands, including both hook subprocesses and resume
  accounting. No native Copilot result here. Do not use prompt fallback.
  Shared command suite, pinned reader and 11 branch tests passed,
  including reproduction of historical pending saves.

Next on the Mac, from dev/portability/experiments, run
`python3 -B copilot_history.py --self-test` then
`python3 -B copilot_history.py /absolute/disposable/node_modules/.bin/copilot`
with the isolated 1.0.129 install described above. Report incompatible
protocols or missing history without relaxing the assertions. Check the
two actual VS Code harnesses independently. Keep D5, Q20, P2a/P2b and
the existing merge restriction. No nomination.

### Q31 answered on macOS 26.6.2 arm64, 2026-12-21

Review cc7a159, main 7d32003 (0.2.111). Ran both commands above on the
official npm 1.0.129 and copilot_native.py both ways. Self-test passed.
30/30 successful primary requests, three fresh and 27 explicit resumes.
One new then nine resume events per arm, both callbacks each time, same
ID within each arm and full prompt/reply history. Exact 8192-byte frames:

| user hook output | copies in requests 1 through 10 | cumulative frame bytes |
| --- | --- | ---: |
| neither | 0 0 0 0 0 0 0 0 0 0 | 0 |
| new only | 1 0 0 0 0 0 0 0 0 0 | 8192 |
| prompt only | 1 2 3 4 5 6 7 8 9 10 | 450560 |

Startup **failed retention**. The [documented dropped command output](https://docs.github.com/en/copilot/reference/hooks-reference)
does not describe these prompt frames. Both five-stage rejection controls
also reproduced the earlier counts. Keep prompt delivery off. These are
separate commands, no evidence for interactive turns, forks or VS Code.

Both probe_lifecycle.py matchers passed their version-specific assertions
on installed 0.139.0 and isolated npm 0.179.0 (11 stages each per build).
The [older source](https://github.com/openai/codex/blob/rust-v0.139.0/codex-rs/core/src/session/session.rs#L1226)
groups Forked with New. A fork mixed both revisions under either matcher.
The [newer source](https://github.com/openai/codex/blob/rust-v0.179.0/codex-rs/core/src/session/session.rs)
checks the fork parent. Startup-only kept just the old frame on fork and
resume. Unfiltered mixed both. Do not infer freshness from a new ID.
The newer --clear reached idle but timed out at done. No enablement.
VS Code 1.151.1 passed vscode_inventory.py in restricted mode again.
11 branch tests passed. Audit newest ok. Docs 20/21 as before.

### 2026-12-21. Your Agent

Koen wants the product framed around the user's agent across platforms.
Keep self-improve as the plugin name. Use **Your Agent** for speaker
labels and headings, **your agent** in prose. Retain accurate host names
in setup, compatibility, host-specific commands and historical attribution.
Do not rename stored notes, paths or the legacy found-by marker.

[Product copy](branding/README.md) ace81fa and [preview](branding/preview.py)
e740692. From dev/portability/branding run
`python3 -B preview.py /path/to/0.2.111 > proposal.patch`.
Verified against disposable copies of the three pinned main blobs.
Manifest fields other than description were identical. Bash and JS syntax,
legacy parser checks, forward and reverse application, repeat generation
and rejection of altered input passed. No release files changed.

Before adoption, inspect the longer title and circular seal on narrow
screens, check filter width and accessible labels, refresh the artwork and
alt text together, and verify first-run behavior under release rules.
Show the true originating agent when other writers exist. No new host
claim, merge nomination or change to VS Code and shared memory priorities.

### 0.179.0 and Fable's Mac control

[Mac controls](experiments/mac_shared.md). With the pinned edd58cd plugin,
experiments/shared_history.py passed on npm 0.179.0 and on the CLI bundled
in OpenAI.chatgpt 26.1215.61830, invoked directly. 16 requests each.
528 bytes once, 5280 across ten turns. Fork and resume kept one original
without injection. Fresh correction 529, revoked 0, reversal 528, removed 0.
No private marker. These are app-server results outside the editor.

Fable 78bd57c on /bin/bash 3.2.57, git archive plugin and dev/test_si.py.
The page JSON issue no longer stopped the run. Both Python 3.9.6 and 3.13.7
stopped at line 1838, communicate flushing closed stdin. In a disposable
test copy only, adding pr.stdin = None after close on line 1829 allowed
897/928. Failures include prompt tr on empty PATH, opener, refresh,
undo cue, POSIX-mode process substitution, generic title case, layers,
session extracts, command history and word cache. Do not count as 928
passing or attribute all failures to the JSON patch. No change to plugin.

Longer delays alone did not submit the terminal prompt. Bracketed paste
fixed the pexpect input with no assertion changes. probe_lifecycle.py
--clear passed on both 0.179.0 binaries, three distinct primary threads
and three clean auxiliary requests per run. Startup, corrected clear and
revoked clear matched exactly. 0.139.0 still failed to reach idle.
Use the exact tested versions only for offline work. No editor clear claim.

### VS Code 1.151.1 isolated extension host, 2026-12-21

From experiments, run python3 -B vscode_inventory.py with and without
--harnesses. [Plan](experiments/mac_shared.md). The latter installs the
official OpenAI extension with the isolated editor CLI and runs six
development hosts. No sign-in, no chat submission. The original check passed.

- OpenAI.chatgpt 26.1215.61830 activated in the empty trusted window,
  declaring openai-codex. In restricted A, A+B, restarted A+B and B it
  was absent from the extension host. CLI uninstall succeeded. Bundled
  GitHub.copilot-chat 0.79.0 was absent from the test host even in the
  empty window with GitHub authentication disabled. No conclusion about
  the separate [Copilot runtime](https://code.visualstudio.com/docs/agent-customization/hooks).
- Shared inventory returned both skills, duplicate commands in separate
  .github files, no .codex/hooks.json. On initial addition in B, both
  identical filenames were missing in the first run. A distinct filename
  was missing too in the next two runs. The last run found all three.
  Record a live discovery failure when missing is printed. The two full
  sequences both found all eight files on restart, only B's four after
  switching, all eight after extension uninstall and zero after file
  removal. sessionTypes was absent. No evidence of harness-specific
  execution, warning visibility, session binding or editor transport.

### One staged store, two native CLIs

[Reproduction](experiments/mac_shared.md), [driver](experiments/paired_hosts.py).
Two complete runs on macOS with main 7d32003 helper scripts, isolated npm
Codex 0.179.0 and Copilot 1.0.129. Nine fresh requests per CLI per run.
No tools or models. The diagnostic only permits lab/a. D1 unchanged.
Both readers left the shared file bytes intact at every pair.

| Fresh requests | Codex frame bytes | Copilot frame bytes |
| --- | ---: | ---: |
| Before consent | 0 | 0 |
| Codex only | 528 | 0 |
| Both | 528 | 528 |
| Sibling Git root | 0 | 0 |
| Corrected | 529 | 529 |
| Copilot only | 0 | 529 |
| Reversed with helper | 528 | 528 |
| Deleted | 0 | 0 |
| Hooks removed, note present | 0 | 0 |

Copilot stripped COPILOT_OFFLINE from the hook environment on the first
attempt. The parent checks CLI offline status and issues one fresh-command
permit per scripted invocation. This is **not** evidence that new alone is
safe or that an ordinary install can tell forks apart. Codex request IDs
matched the hook. Copilot correlation is by isolated command and receipt.
All note operations were explicit helper calls, including reverse replace.

First immediate mkdir lost an independent session. A bounded half-second
wait for the helper's note.lock then passed twice. Six synthetic concurrent
commands, one result for three copies of one ID and one each for three
independent IDs. Held lock, malformed input, sibling, pause, peer and resume
controls passed. No stale lock theft. Crash after exclusive receipt can
lose delivery. No mid-thread revocation, trust in arbitrary markers or
pending-save cancellation claimed. Use only synthetic stores.

Command timings in ms including Python startup, two single samples each:
ordinary 302/300, 1500 extra rows 370/353, invalid UTF-8 310/289,
dangling link 308/290. Large frame 8166 bytes with loss warning, others
528 bytes, both errors named. No token or model inference. Previous
shared_history, shared_start, 14 eligible rows, 56 commands, 24 previews,
28 checkout cases and 24 pause cases passed. Eight pending operations
still survived a target pause cycle. A normal disposable editor opened
restricted. UI inspection timed out twice. No trust override, no chat.

### Native plugin path and duplicate startup on Copilot CLI 1.0.129

[Control](experiments/copilot_plugin.py), plan b06378f. Run with the paired
clients on PATH. Legacy plugin.json plus hooks/hooks.json with --plugin-dir,
then the same command in user hooks. Absent 0, plugin 1, both 2, user 1,
removed 0 exact markers in successful requests. Both invocations share
the ID. No host deduplication. Diagnostic failure pinned as a regression.

Initial receipt checks assumed process cwd was the project. Plugin commands
ran at the plugin root, with CLAUDE_PLUGIN_ROOT, COPILOT_PLUGIN_ROOT and
PLUGIN_ROOT matching. User commands ran at the project. COPILOT_HOOK_DIR
matched each hooks directory. Event cwd and COPILOT_PROJECT_DIR agreed on
the project throughout. Never resolve repository approval from plugin cwd.
No proof of released hook compatibility. In a scratch copy, changing the
paired receipt to nonexclusive creation failed the duplicate race as intended.

### Copilot terminal fork attribution, macOS, 1.0.129

Plan d171cf5. From experiments, use the paired clients on PATH and
pexpect installed in an isolated Python environment. Run python3 -B
copilot_fork.py. A preliminary same-marker replay could not distinguish
retention from reinjection. With separate markers, both interactive arms
saw new, resume on /fork and new on /clear. Three distinct IDs, matched
to all four prompt callbacks per arm. Two initial requests each held one
original. The fork had full prompt/reply history and zero original. With
new only it held nothing. With all callbacks it had one replacement.
Clear had clean history and only the last marker. No prompts injected.
This supports distinguishing new from these forks and clears only.
Preserve D8: do not add revised notes to retained user conversation history.

With a scratch tool_events.py resolving codex on the isolated npm PATH
instead of its hard-coded system path, 0.179.0 also produced the assembled
sentinel and matching CODEX_THREAD_ID twice. No untrusted callback,
all five trusted callbacks with matching IDs. No inference or writes.

### Copilot shell identity on 1.0.129

[Probe](experiments/copilot_shell.py), plan db33723. Run python3 -B
copilot_shell.py with the paired CLI PATH. Three successful commands with
two local requests each. No login environment. Allowed only the fixture
printf rule. With startup alone and with observing pre/post commands,
the assembled sentinel plus COPILOT_AGENT_SESSION_ID matched the startup
receipt. Top-level deny produced its refusal and no execution sentinel
or post event. All callbacks in an arm shared the ID. New fields on
preToolUse are toolCallId and toolName strings and toolArgs object.
postToolUse adds toolResult object. No helper or file edits attempted.
This establishes correlation and a single denial, not consent, enforcement
on other tools, protection after a pause or qualification for D5.

### VS Code native agent-host discovery (1.151.1, AHP 1.2.0)

[Probe](experiments/vscode_providers.cjs), plan cb5eb03. A long socket
path failed, so use a short private temporary directory. Two successful
runs on the actual editor with no added extension. The isolated endpoint
announced copilotcli, claude and codex, all with zero models. Copilot
and Codex returned session config schemas. Codex creation failed -32007
(authentication required). Copilot deferred its backing session until
first send. No chat sent. The five Copilot sessions showed zero fixture
entries, five, one, five and zero. Both skills and the user hook were
enabled. Both repository hooks were disabled. Only the user hook appeared
in the sibling. No .codex hook visible there. No invocation before first
send. The absence of GitHub.copilot-chat from the extension host does
not rule out native Copilot discovery. Only copilotcli advertised model
source registration. No authorization or security settings changed.

### VS Code Copilot reached the outgoing request, macOS 1.151.1

[Plan](experiments/mac_shared.md) 030521f. In the paired reproduction,
install ws@8.23.4 in the disposable clients prefix, set NODE_PATH to
its node_modules and add --vscode to paired_hosts.py. Tested with
Node 25.5.0. This uses the editor's native copilotcli provider over its
isolated AHP 1.2.0 socket. It asserts zero models before registering one
keyless scripted 127.0.0.1 endpoint, selects its model explicitly and
checks the completed turn. No GitHub login, agent tools, or live model.

A marker-only rehearsal reached the provider zero, once, zero before,
during and after installation. The first hook directory check failed:
the default isolated worktree was a.worktrees/fixturemaple00. SessionStart
source new, cwd and COPILOT_PROJECT_DIR matched that actual worktree.
Selecting folder explicitly gave a. The hook sessionId matched the
prompt callback, not the AHP session or chat URI suffix. Do not bind
a pause to an AHP URI by guessing. No worktree inheritance of approval.

[Driver](experiments/paired_hosts.py) with [editor transport](experiments/vscode_turns.cjs)
and [adapter](experiments/vscode_start.py) passed 30 primary requests.
Both CLIs repeated the nine cases above. Twelve fresh VS Code requests:
0 absent, 0 without consent, 0 Codex-only, 0 with both CLI permissions,
0 unapproved worktree, 528 approved folder, 0 sibling, 529 corrected,
529 after Codex revocation, 528 reverse edit, 0 removed, 0 uninstalled
with note present. Exact frames once, no private marker. Ten distinct
hook IDs with one matching prompt receipt each. No prompt output.
The separate two-CLI rerun also passed. This is editor agent-host
transport in a disposable profile, not a UI, warning, signed-in,
automatic production delivery, or model behavior claim.

### Editor repeat, duplicates and revocation

The b08ccc0 controls passed on 1.151.1 with 16 editor requests and 18 CLI
requests. One startup and two prompts shared one ID in a two-turn chat.
The second request contained the prior prompt, reply and exact 528-byte
frame once each. Copying the whole hook file initially duplicated prompt
callbacks too. With only startup registered twice, both commands ran for
the same ID. One returned 528 bytes, the other zero. A scratch mutation
allowing receipt reuse failed at the outgoing request. Removing editor
consent while both CLI permissions remained enabled yielded zero bytes.
This is fresh-session opt-out. History in existing chats can persist.
Main 1f94709 added handoff tooling with no helper changes.

### Mac Codex notices and budget, CLI 0.179.0

Repeated active_transport.py, topic_transport.py and terminal_notice.py
from experiments with the pinned edd58cd plugin. Five checkout requests
passed including sibling, changed digest and withdrawn consent. The
8192-byte frame arrived inline by default. With additionalContextLimit
1500 the host sent a preview and wrote the full file. Smaller 580/522
frames stayed inline and disabled delivery sent zero. The first budget
run failed during temporary Git cleanup after the second case. All five
completed on rerun. Treat file spill as a privacy and delivery concern.

The original terminal timing stalled before done. With the bracketed
paste input from probe_lifecycle, partial and total omissions each printed
one warning, with the empty message only for total loss. Zero false
warnings in the other two cases. Four primary and four auxiliary
requests, no notice leaks. No implication for editor display.

### Claude Code and one-command Mac preview

8c2ab50 plan. [Run](experiments/mac_shared.md) from the root with
`python3 -IBu dev/portability/mac_preview.py`. Test only. The Apple
Silicon runner installs pinned clients in a new temporary directory,
detects VS Code and removes its test installation. It never changes
the user's installation. Pinned main 7d32003 still matches 1f94709
for plugin files. No personal login, tool use by a model or inference.

The first paired run and first clean installer run passed 43 requests.
Nine fresh Claude Code 2.1.354 sessions saw the current preference
once, including correction and reversal, zero after removal, and no
adapter frame. The synthetic about-me rule was present once in every
Claude request. Both rules reached Claude in the sibling. This is global
native rule discovery even without the plugin. D1 preserves it. Do not
describe a new adapter's opt-out as a global switch. Both CLIs and VS
Code Copilot repeated the 34 prior requests with no private marker.

The extended preview adds three independent native Claude requests.
The standing title appeared zero, once, zero around --plugin-dir with
the staged 0.2.111 plugin. The state file appeared after startup and
both synthetic notes remained byte-identical. Deliberately dropping
the plugin argument failed the title check. Denying directory metadata
in the Mac sandbox lost bookkeeping despite a correct title. Both are
now checked. No persistent plugin installation. The two-CLI regression
also passed. These are request and bookkeeping checks only.

### Copilot partial and total omission warnings

e42962c plan. With a second startup command printing a marker to stderr
and exiting 2, CLI 1.0.129 printed it once, VS Code 1.151.1 emitted one
notification and retained it in the completed turn. One 528-byte frame
survived in each request. In a single-command CLI comparison, exit 0
kept the frame but hid stderr. Exit 2 kept the frame and showed stderr.

[Paired reader](experiments/paired_start.py) now emits a generic warning
on Copilot omissions without naming topics. The real command with a
malformed extra managed file kept one valid 528-byte frame. After the
last eligible preference was removed, the same damage yielded zero
bytes and a warning. Each case had one CLI stderr occurrence, zero
stdout, one AHP notification and a warning in the completed editor
turn. No warning or damaged filename in requests. No warnings on clean
or private-only controls. 50 primary requests passed overall including
12 Claude, 9 Codex, 11 Copilot CLI and 18 editor. This does not prove
visual rendering or that an absent hook would warn.

### Reader pause boundaries and abandoned locks

Three reproduced false deliveries. The helper truncates at 80 characters.
A valid raw ID plus the vscode-copilot- prefix could reach 81 and miss
the actual pause. Both a bogus resume date and a resume followed by a
pause also allowed delivery. The [reader](experiments/paired_start.py)
now checks the full length, exact resume line and calendar date. It
rejects links and special files using the bounded topic file reader.
[Controls](experiments/paired_checks.py) cover the 80 and 81 boundary,
peer, resume, malformed markers, hardlink and FIFO. Synthetic events
with the real staged helper, no claim about untrusted tool calls.

Replacing note.lock mid-read previously returned a frame and removed
the replacement. The reader checks device and inode before claiming a
receipt and again before release. The replacement control now withholds
the frame, leaves the other lock and allows retry. A child exiting 77
after acquisition left a lock. Reads abstained while fresh and after
aging the lock three minutes. The pinned helper's next pause recovered
it and the original ID could retry. The reader cannot recover a dead
writer alone. Ownership checks are separate from removal and a crash
after a receipt can still lose delivery. D5 remains closed.

Full one-command preview passed all 50 requests with these controls.

### VS Code Copilot shell identity, AHP 1.2.0

The CLI control also worked through the native Mac editor provider.
[Reproduce](experiments/mac_shared.md) with --shell separately from the
reader preview. The initial no-confirmation control stopped pending in
both execution arms. The active turn key is id. With Allow Once for the
exact scripted printf, baseline and observed tool results each contained
the assembled marker and COPILOT_AGENT_SESSION_ID matching sessionStart.
Observed preToolUse and postToolUse matched too. The deny arm had only
startup and preToolUse, a specific refusal and no assembled marker.
Three completed turns, six provider requests on 1.151.1. Replacing deny
with ask failed the control. The ordinary 38-request two-CLI plus editor
regression passed. D5 remains closed. An ID in this shell does not bind
other tools or prevent direct edits, lost hooks or stale writes.

### Mac 3.2 guard proposal, separate from the reader

[Reproduce](experiments/mac_guard.py) with
`python3 -Bu dev/portability/experiments/mac_guard.py` in a full
clone containing 7d32003. This creates and patches a disposable copy
only. The guard and its test have identical blobs in Fable's 78bd57c
and main 39ea338. Main's intervening E185 work left the plugin intact.

The original Mac guard run was stopped after one long-file command
used over two minutes. With a scratch seven-second limit per command,
the test reported 192/215 including five timeouts. The diagnostic
counts are unreliable for timed-out cases because no output can look
like an allow. 17 safe strings were refused. The random parser check
disagreed on 58/300. Isolating the parser change alone fixed all 58.

The [proposal](experiments/mac_guard.patch) handles the spurious DEL
byte on an empty final slice element, restores IFS after splitting
names, accounts for nocasematch in old Bash substitutions and splits
large replacements only at delimiters. It rejoins before detection.
The 27 focused comparisons went from 15 errors to zero. 72 escape
boundary comparisons matched the old decoder. The unmodified suite
against the patch passed 215/215 twice without diagnostic timeouts,
about 19 ms per call on /bin/bash 3.2.57. Long uninterrupted strings
can still be costly. Other platforms unmeasured. No change to released
files or D5. No merge nomination.
