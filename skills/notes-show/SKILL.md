---
name: notes-show
description: >
  This skill should be used when the user asks "what have you saved", "what do you know
  about <tool>", "show my notes", "what did you learn", or runs /self-improve:notes-show.
  It lists the personal notes and skills the self-improve plugin has written and the most
  recent changes, without modifying anything.
metadata:
  version: "0.1.0"
---

# Show what is saved

Give the user a quick, read-only view of what the plugin has written. Change nothing.

1. List each file in `~/.claude/rules/` that starts with `<!-- managed by self-improve -->`, with its number of fact lines out of the 30-line cap. If the user named a tool, show that file's lines in full; otherwise show the three most recent lines per file.
2. If the current repo has a `CLAUDE.local.md`, show its fact lines.
3. List the skills this plugin created or fixed, from `~/.claude/self-improve/log.md`.
4. Show the last 10 lines of the log.

Close with one line on how to change things: say "undo that" right after a save, name a line to remove, or ask for a cleanup.

If nothing has been saved yet, say so and mention that the learn-repo skill can write the first notes from the current repository.
