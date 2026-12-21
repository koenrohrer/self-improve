# F55 released command control

Run `python3 dev/portability/experiments/copilot_release.py DIR` with
DIR pointing to the plugin directory from 0b67a35 (0.2.102). Copy only
the six pinned files into temporary storage. Use fresh homes and Git
repositories. No host, model, installation, network or tool execution
requested by a payload. Use a missing path inside the temporary tree for
the unresolved-root control. Unsetting the variable would read /hooks.

Use the [GitHub hooks reference](https://docs.github.com/en/copilot/reference/hooks-reference)
PascalCase inputs. Run the two SessionStart commands, UserPromptSubmit,
and the rules guard for Write and Edit directly in Bash. Compare clean
text with a generated synthetic token, passed only through stdin.
Do not print payloads. Reject token echoes, persistence or repo changes.

Record plain text versus JSON, startup state creation, exit codes and
top-level versus nested deny. Require actual guard discrimination with
a valid root. A zero exit without denial when the script cannot load is
a silent failure at the command boundary. Plain startup text cannot
establish additionalContext delivery. Command prompt output is dropped.
Even a nested deny leaves host enforcement unknown.

Keep writes off. Only a separate isolated CLI run with the unmodified
plugin alone can establish discovery, root resolution, matcher dispatch,
context and actual blocking. Never treat this control as VS Code evidence.
