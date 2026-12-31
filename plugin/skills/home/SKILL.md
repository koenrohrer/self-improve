---
name: home
description: >
  This skill should be used when the user asks what the self-improve plugin is doing or can
  do, at a glance: "what can self-improve do", "self-improve status", "self-improve help",
  "is self-improve on", "how do I use self-improve", or runs /self-improve:home. It shows
  one short screen: mode, whether saving is on, counts, what is due, the latest saves and
  what to say next. It changes nothing. To see the notes themselves use notes-show; for a
  period of time use digest; to test the install use doctor.
metadata:
  version: "0.2.146"
---

# Home

One screen that says where the plugin stands and what the user can say. Read-only: write nothing.

1. From the current repo, run `bash "${CLAUDE_PLUGIN_ROOT}/hooks/si.sh" status ${CLAUDE_SESSION_ID}`. If the session id still reads as a `${...}` placeholder, leave that argument out.
2. Show the output exactly as printed, inside one code block, and add nothing: no summary, no advice, no closing line. It is sized to fit a phone screen.

If `bash` cannot be run, write the same lines yourself, in this order, from the files:

```
self-improve <version> | mode: <mode from settings.md, default auto> | saving: on
Notes: <fact lines> in <managed files in ~/.claude/rules> files (cap <cap> per file) | personal skills: <folders in ~/.claude/skills with a SKILL.md>
Skills it made: <names from the "new skill" lines of log.md whose folder is still there, newest first; leave the line out if there are none>
Next notes check: <cleanup_due> | next weekly look back: <digest_due, or off>
Waiting: <number of done-once lines> workflows done once, a skill the next time you ask
Saving is off in: <no_save paths from settings.md; leave the line out if there are none>
Last saves:
<the last three lines of ~/.claude/self-improve/log.md, newest first>
You can say: "what have you saved" | "what did you learn this week" | "clean up my notes" | "don't save anything this session" | "switch to auto mode"
Check the install: /self-improve:doctor
```

Use `Notes: none yet`, `Waiting: nothing` and `Last saves: none yet` when there is nothing to count.
