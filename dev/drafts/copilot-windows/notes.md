# VS Code Copilot on Windows: what the documentation says, what was seen, what is open

Read on 2026-12-21. VS Code pages carry the date 12/15/2026. Seen with VS Code 1.151.1 on GitHub's `windows-2025`, no login, a stand-in for the model.

## What the documentation says

| What | Page |
|---|---|
| Install from source: `Chat: Install Plugin from Source`, or `Chat: Open Customizations`, Plugins, + ; a repository, a git address or a local folder. Needs `chat.plugins.enabled` | code.visualstudio.com/docs/agent-customization/agent-plugins |
| Plugins blocked by policy stay visible, greyed out, "managed by policy" | code.visualstudio.com/docs/enterprise/manage-ai-settings |
| The Hooks page shows "Won't run" with the reason. A failed hook shows a line in the chat | code.visualstudio.com/docs/agent-customization/hooks |
| Policies: `ChatPluginsEnabled`, `ChatHooks`, `ChatAllowManagedHooksOnly`, `ChatStrictPluginOnlyCustomization`, `ChatStrictMarketplaces`. `Developer: Policy Diagnostics` shows what is in force | code.visualstudio.com/docs/enterprise/manage-ai-settings |
| A `plugin.json` in the plugin's root with the Agent Plugins `$schema` goes before `.claude-plugin/plugin.json`; hooks are then read only from `com.github.copilot/hooks/hooks.json`; `PLUGIN_ROOT` names the folder | code.visualstudio.com/docs/agents/reference/agent-plugin-reference; docs.github.com/en/copilot/reference/copilot-cli-reference/cli-plugin-reference |
| `sessionStart`: only `additionalContext` of the output is used. `preToolUse`: `permissionDecision`, `permissionDecisionReason`. Exactly one JSON document. **A `preToolUse` command that fails denies the call**; one that times out does not. `userPromptSubmitted`: the output is dropped | docs.github.com/en/copilot/reference/hooks-reference |
| Fields of a hook: `bash`, `powershell`, `timeoutSec` (30), `matcher` on the tool's name, anchored | the same page |
| PowerShell 7 is asked for on Windows. Seen: without it 5.1 is taken, for hooks and for the model's commands | docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/use-hooks |
| Neither `~/.claude/rules` nor `CLAUDE.local.md` is on Copilot's list of instruction files | code.visualstudio.com/docs/agents/reference/custom-instructions-reference; docs.github.com, "Add custom instructions" |
| The older Local kind of session takes `hookSpecificOutput`, minds no matcher, and reads `~/.claude/rules` and `CLAUDE.local.md` itself. To be removed in February 2027 | code.visualstudio.com/docs/agents/reference/hooks-reference; the source, `promptFileLocations.ts` |

A hook cannot notice a policy that switches hooks off, because then no hook runs. That is why it stands in the guide and in the doctor skill.

## What was seen

- **0.2.125 blocks Copilot on Windows**: 8 of 8 tool calls denied, ordinary edits and shell commands too. Its hooks are bash text, PowerShell gives a parse error, and Copilot does not know the `if` filters, so every edit counts. The Windows port alone ends that (0 of 8), at five guard starts for each edit.
- A hook is started as `pwsh.exe -nop -nol -c "<their wrapper> <our text> <their check>"`, no `-ExecutionPolicy`, in the plugin's folder. The project's folder is `cwd` in the input. Input and output as UTF-8 bytes hold accents.
- Input at the start: `{"sessionId","timestamp","cwd","source":"new","initialPrompt"}`. Before a tool: `{"sessionId","timestamp","cwd","toolCallId","toolName","toolArgs":{...}}`; `create` has `path`, `file_text`; `edit` has `path`, `old_str`, `new_str`; `powershell` has `command`.
- In the Agent Plugins form only the top-level `permissionDecision` counts; the nested form is passed over without harm. Both are printed, for the older kind of session.
- The start text is there once, stays in later turns, and is still there once after VS Code was closed and the chat opened again.
- `cwd` can come in the short form of Windows (`c:\Users\RUNNER~1\...`) and with a small drive letter, in the same window where it was long a minute before.
- Installing: `koenrohrer/self-improve` alone fails ("No plugin.json found in repository"), `koenrohrer/self-improve:plugin` works. Both need git on the PATH. A local folder does not. The folder is copied to `~/.copilot/installed-plugins/_direct/<name>-<hash>`, and the mark of a downloaded file is copied with it.
- **The scripts and Windows' own rule for scripts.** With PowerShell 7 they run. With 5.1 alone and no policy set by anyone, which is how a new Windows laptop comes, the rule is `Restricted` and nothing runs: the start then says so in one line, and no call is blocked. After `Set-ExecutionPolicy RemoteSigned -Scope CurrentUser` they run; files still marked as downloaded do not.

## Decisions

- The plugin does not change the rule for scripts, not even for its own process. `dev/test_windows.py` holds it to that, and the owner's word is "never a way around a company's policy". The person does it, with the guide.
- "About me" notes are not handed over, as with `agents on copilot`. The start text sends a lasting preference to `working-style`, so that it is not lost.
- Handed over: at most 20,000 characters, what the user said first, the rest is named.
- A repo's notes only when the plugin wrote that file (`repos.list`) and git does not track it. In a git repo without git nobody can tell, so they stay out.
- On a Mac and Linux the hook file does nothing (`"bash": ":"`). There `agents on copilot` is the way.

## Open

- A real model with a subscription. The owner's laptop.
- VS Code's Plugins page itself was not clicked; the request behind it was sent.
- Seen on the way, in the port and not changed here: `Get-RepoFile` in `si.ps1` asks git for `CLAUDE.local.md` in exactly these capitals, while Windows takes `claude.local.md` for the same file. `ls-files -- ':(icase)CLAUDE.local.md'` finds both.
