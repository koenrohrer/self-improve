# Mac native integration controls

No inference, tools from a model, credentials or personal configuration.
Use separate scratch profiles. A missing receipt, unsupported interface
or unexpected request blocks that claim. Keep D5, Q20 and P2 gates.

1. Repeat shared_history.md on exact 0.179.0, npm and the official
   extension binary separately. Use the same assertions. For --clear,
   retry terminal input with a longer paste delay. Require distinct IDs,
   startup then clear twice and the existing full request checks.
2. [Extension tests](https://code.visualstudio.com/api/working-with-extensions/testing-extension)
   on a fresh isolated install. Compare restricted single and multi-root
   workspaces, restart and removal. Inventory actual extension versions,
   activation, session contributions and available diagnostics separately
   from shared skills/hooks. Require no cross-root inventory attribution,
   duplicate files counted separately, no synthetic files left after
   removal. No trust bypass or authenticated chat. Only a native event
   receipt proves invocation, only an exact loopback frame proves transport.
3. Pair successful fresh offline Copilot 1.0.129 and Codex 0.179.0
   processes against one synthetic helper store, with explicit diagnostic
   registrations only. Require identical whole frames after save, replace,
   reverse replacement and removal. Reject private, sibling, revoked,
   stale and duplicate context. Compare store bytes before and after reads.
   Check missing consent, malformed policy, simultaneous receipts, pause,
   lock and uninstall. Report failures separately. No production loader
   for unqualified sources. Measure wall time and bytes separately.

## One-command Mac preview

From this branch in a full clone containing 7d32003, run
`python3 -IBu dev/portability/mac_preview.py`. Requires Apple Silicon
macOS with sandbox-exec, Git, Python 3.9+, Node and npm. Tested with
macOS 26.6.2 and Node 25.5.0. Downloads pinned CLI packages and ws
from npm with install scripts disabled. Opens a disposable editor
when VS Code is at its standard /Applications path. Otherwise reports
the omission and runs CLI checks only. Unknown versions or failed
assertions stop the test. Temporary profiles and packages are removed
on normal completion. No real install or credential needed.

[Claude user rules](https://code.claude.com/docs/en/memory) are global.
A lab-only directory link points native discovery at the same rules
that the paired readers use. A separate sandboxed profile compares
without, with and without the staged 0.2.111 plugin. Both use a local
[Messages stream](https://platform.claude.com/docs/en/build-with-claude/streaming),
a dummy key, no tools and no session persistence. The Mac sandbox denies
by default, with explicit file paths and only the fixture port allowed.
If unavailable, do not run Claude without it.

## Reproduce the paired CLI installation separately

Use a disposable checkout, directory and profiles, never a real user install.
From the repository root on macOS (Python 3.9+, Git, Node, npm):

```sh
lab=$(mktemp -d)
mkdir -p "$lab/tmp" "$lab/home"
export HOME="$lab/home" USERPROFILE="$lab/home" TMPDIR="$lab/tmp/"
export CODEX_HOME="$HOME/.codex" COPILOT_HOME="$HOME/.copilot"
export GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1
git archive 7d32003 plugin | tar -x -C "$lab"
npm install --prefix "$lab/clients" --ignore-scripts --no-audit --no-fund @openai/codex@0.179.0 @github/copilot@1.0.129
PATH="$lab/clients/node_modules/.bin:$PATH" python3 -B dev/portability/experiments/paired_hosts.py "$lab/plugin"
```

The final command stages two pinned helper files, sets up disposable
hooks and loopback providers, checks both versions, runs controls and
removes both registrations. It discards the inner test profiles. The
outer directory holds the two clients and helper for another run.
The new Copilot command is a diagnostic with a single-use file created
by the driver. A host event by itself is insufficient. Do not reuse this
registration in personal profiles. No private or checkout data enabled.

## Further native controls

Check official Copilot CLI --plugin-dir loading with a disposable manifest,
plugin hooks/hooks.json, an identical command in user hooks, and both
removed. Use the same offline version and scripted local completions.
Count invocations, resolved root variables, sources, matching IDs, and
exact frame multiplicity independently. Never depend on deduplication
without evidence. Missing output or duplicate context fails that route.
No released hook execution. No live models.

## Interactive fork attribution after the plugin control

An exploratory 1.0.129 terminal replay returned the same marker from
every startup callback. Two original turns, /fork and /clear showed one
copy per request, with sources new, resume, new. That cannot distinguish
inheritance from a new injection. Compare a different marker per callback
against no output on resume. Use the CLI's single-session trust choice
only in a newly created empty Git repo. No tool permissions. Require
exactly four primary requests, intact parent prompts and replies on fork,
clean history on clear, three distinct IDs, matching prompt receipts and
one callback per session. An original marker on fork means retention, a
resume marker means injection. Both blocks reinjection. Neither means
loss. Clear must have only the final marker. Preserve D8 regardless.

## Shell identity, offline 1.0.129

Use a single fixed printf from a loopback scripted tool call. Check the
assembled sentinel and COPILOT_AGENT_SESSION_ID in the result against
the new sessionStart ID. Allow only printf for this disposable command,
no login environment. Compare no pre-tool hook, observed pre-tool hook
and top-level deny. Require no execution sentinel on deny, an explicit
refusal, and hook IDs equal to startup. Capture field types only. Missing
proof of execution counts as inconclusive, never a successful block on
its own. No helper or note writes. Keep D5 closed.

## VS Code agent-host discovery

Use the [AHP root](https://github.com/microsoft/agent-host-protocol/blob/main/docs/specification/root-channel.md)
of an isolated editor, independent of extension activation. Only use a
socket in that editor's disposable user-data tree or scratch directory.
No credentials from elsewhere. No turns, auth, trust override or model.
Check provider registration, session config, session creation, enabled
flags and removal. Record denied sessions, do not substitute another
provider. In initial diagnostics copilotcli exposed customizations before
the first send and codex required sign-in. Compare empty, installed,
switched, returned and removed. No workspace crossover. Two identical
commands in distinct files must be counted independently. A user hook
must be distinguished from a disabled repository hook. No command
invocation expected in deferred sessions. Keep the workbench probe separate.

Run on the Mac from experiments with Node 25.5.0, using a scratch ws
installation (`npm install --prefix "$lab" --ignore-scripts ws@8.23.4`):
`NODE_PATH="$lab/node_modules" node vscode_providers.cjs`. Only this
process's disposable user-data tree is queried. Keep its path short
because a long Unix socket path failed on the first attempt.

## Copilot editor request boundary

The [AHP registered model source](https://github.com/microsoft/agent-host-protocol/blob/main/docs/guide/model-sources.md)
capability is present on the editor's copilotcli provider. Test the
[VS Code format](https://github.com/microsoft/vscode/blob/5333c1dd678257d8b3d71cbd683e0923ad2d3d0d/src/vs/platform/agentHost/common/byokModelSource.ts)
with a keyless completions provider at an ephemeral 127.0.0.1 port only.
Require an empty model catalogue first and explicitly select the sole
fixture model returned by this source. Stop if unavailable or denied.
No login, tools, paid API, live response or auto-approval. Compare fresh
sessions without and with a user sessionStart hook, then after removal.
Require correct directory, nonempty distinct IDs, new source, exact
synthetic marker once per enabled primary and zero on controls. Count
auxiliary requests separately. If successful, repeat the paired helper
edit sequence and repository controls through the same interface.
No interactive UI or model claim from protocol transport.

## Editor repeat and duplicate controls

After a successful paired run, repeat an approved request in the same chat
and register a second copy of the user command in a fresh session. Require
one exact frame per outgoing request, unchanged prior conversation and one
initial startup frame per session. Report both callback counts. Distinct
IDs between fresh sessions, same prompt ID on repeat. Keep the editor
permission independent and verify its revocation while CLI permission is
still on. No prompt injection. A mutation allowing a duplicate receipt
should fail if the host invokes both commands.

## Claude native scope

Check whether an isolated Mac process can reach only a scripted loopback
Messages endpoint with synthetic credentials and no access to personal
profiles or Keychain. Stop without a turn if isolation is unavailable.
Use fresh sessions, no tools and synthetic preferences from the pinned
helper. Require exact original, changed, restored and absent markers,
no stale or duplicate markers, and no note changes. Distinguish native
rules discovery from plugin activation. Measure private and sibling
scope separately because existing user rules can apply globally.
No custom reader added to Claude and no live inference.

## Copilot warning channel

Compare a successful startup alone with the same frame plus a second
[exit 2 command](https://docs.github.com/en/copilot/reference/hooks-reference).
Use a receipt and synthetic stderr sentinel. Check for actual execution,
one exact context frame and no sentinel in any provider request. Measure
the sentinel separately in CLI output, editor protocol notifications
and finished chat. Absence leaves visibility unresolved. Protocol
visibility alone cannot establish rendering in the workbench.

## VS Code Copilot shell scope

Run `NODE_PATH="$lab/node_modules" node vscode_providers.cjs --shell`
from experiments with the same isolated ws install. This separate mode
uses the three Copilot CLI shell controls and the same fixed printf. The
[AHP test client](https://github.com/microsoft/agent-host-protocol/blob/main/docs/specification/chat-channel.md)
checks the active turn, tool and exact arguments before choosing the
offered Allow Once in the two execution controls. No permission changes
persist. A confirmation request in the denial arm fails the test. No
notes, helper commands, login shell, external provider or live model.
