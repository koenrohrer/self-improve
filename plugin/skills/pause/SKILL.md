---
name: pause
description: >
  This skill should be used when the user wants the self-improve plugin to stop or resume
  saving: "don't save anything this session", "pause self-improve", "this one is off the
  record", "resume saving", "never save in this repo", "stop taking notes here", "save in
  this repo again", or runs /self-improve:pause. It pauses saving for the current session,
  or switches it off for one repo, and turns either back on.
metadata:
  version: "0.2.133"
---

# Pause saving

Two switches. Both are personal, both can be undone, and neither puts anything in the repo.

- **This session.** Nothing is saved until the session ends or the user says "resume saving".
- **This repo.** Nothing learned while working in this repo is saved, in this session or any later one, until the user says "save in this repo again". Meant for client code and anything restricted.

Pick the one the user asked for. "Don't save anything" with no "repo" or "here" means this session.

## Do it

Run the matching command and give its one-line output as your confirmation. Then carry on with whatever else the user asked.

| The user wants | Command |
|---|---|
| pause this session | `bash "${CLAUDE_PLUGIN_ROOT}/hooks/si.sh" pause ${CLAUDE_SESSION_ID}` |
| resume this session | `bash "${CLAUDE_PLUGIN_ROOT}/hooks/si.sh" resume ${CLAUDE_SESSION_ID}` |
| switch this repo off | `bash "${CLAUDE_PLUGIN_ROOT}/hooks/si.sh" repo-off`, run from inside the repo |
| switch this repo back on | `bash "${CLAUDE_PLUGIN_ROOT}/hooks/si.sh" repo-on`, run from inside the repo |

If the session id in the command is not a real id (it still reads as a `${...}` placeholder), use the id from the reminder that came with this prompt ("Session id for the pause skill: ..."). With neither, skip the command for a session pause and confirm with the same line; the pause then holds from this conversation alone.

If `bash` cannot be run, write the files yourself:

- session: the single line `paused <YYYY-MM-DD>`, or `resumed <YYYY-MM-DD>`, in `~/.claude/self-improve/paused/<session id>`
- repo: add or remove the line `no_save: <full path of the repo root>` in `~/.claude/self-improve/settings.md` (a file with only that line is fine)

## While saving is off

- Write nothing to notes, skills, the change log or the state file: no facts, no skill fixes, no done-once lines, no proposals. What came up during this stretch is not saved later either, also not after "resume saving".
- Do not bring the plugin up. The reminder on each prompt repeats the state, so there is nothing to track. If the user tells you a fact you would normally save, add one line, `Not saved: saving is paused for this session.` or `Not saved: saving is off in this repo.`, so they are not left guessing.
- One exception: when the user explicitly asks you to remember something, save that one thing with the note command and its `--asked` option (the capture-knowledge skill has the command; without the option it declines while saving is off). End with the two lines it prints: the `Saved:` line and `Saving is otherwise paused.` or `Saving is otherwise off in this repo.`
- The user's own work goes ahead as always: edits, commits and files they ask for are not "saving". The secret guard stays on.
- Settings requests, "what have you saved", the home screen and the doctor still work.
