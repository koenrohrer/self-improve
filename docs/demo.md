# A real run, 28 seconds

<picture>
  <source media="(prefers-reduced-motion: reduce) and (prefers-color-scheme: dark)" srcset="../assets/readme/demo-dark-still.svg">
  <source media="(prefers-reduced-motion: reduce)" srcset="../assets/readme/demo-light-still.svg">
  <source media="(prefers-color-scheme: dark)" srcset="../assets/readme/demo-dark.svg">
  <img src="../assets/readme/demo-light.svg" width="762" alt="A terminal in which four commands of the plugin are typed and answered. The text below says the same.">
</picture>

- **Real:** every command was run as it stands there, in an empty home, and what is under it is all it printed, wrapped to fit. `si.sh` is
  `plugin/hooks/si.sh`, the script the plugin's hooks and skills call.
- **Written by hand:** the lines that begin with `#`. They say when each command is run in a session. The typing speed and the pauses are set too.
- **Not shown:** your agent. No model was run for this. In a session Claude Code runs the second command by itself, and your agent runs the others.
- **Before the recording:** saving without asking was switched on (the plugin asks first until you change that), and one session was started so that the welcome was over.

The key is made up. `python3 dev/demo.py` records it again.

## The same as text

```
# Monday. You say: we never deploy on Fridays after 14:00. Your agent saves it:
$ echo "Never deploy on Fridays after 14:00" | si.sh note deploys
Saved: Never deploy on Fridays after 14:00 -> ~/.claude/rules/deploys.md

# Friday, a new session. You ask for a deploy, and your agent is told first:
$ echo '{"session_id":"2","prompt":"deploy the shop to production"}' | si.sh prompt
self-improve: You have saved notes on deploys in your rules. If this task touches
one of them, read those notes again before you act and follow the conventions they
show here too, with this repo's own names: a note about a tool holds wherever the
tool is used, also when it names the repo it was seen in. Do not mention this
reminder in your reply.

# A key does not get into the notes:
$ echo "The Portkey key is sk-test-FAKEFAKEFAKE1234FAKE" | si.sh note portkey
Not saved: the text looks like it contains an API key. A secret value is never
saved. Save where it lives instead (the name of the variable, or the vault path),
and tell the user in one line that the value was left out.

# The Friday rule turns out to be wrong. You say: undo that.
$ si.sh undo
Undone: no longer saved: Never deploy on Fridays after 14:00 ->
~/.claude/rules/deploys.md
```
