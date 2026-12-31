---
name: notes-show
description: >
  This skill should be used when the user asks what is saved right now: "what have you
  saved", "what do you know about <tool>", "show my notes", "list my notes", or runs
  /self-improve:notes-show. It lists the personal notes and skills the self-improve plugin
  has written and the most recent changes, without modifying anything. For what changed
  over a period (this week, since a date), use the digest skill.
metadata:
  version: "0.2.146"
---

# Show what is saved

Give the user a quick, read-only view of what the plugin has written. Change nothing.

Wherever you show a note, show the line as it stands in its file, bracket included: `(2026-12, told by user)` or `(2026-12, found by Claude, check: ...)`. The bracket is how the user sees which lines are their own word and which ones you worked out, so do not shorten it, drop it or reword it ("told by you").

`bash "${CLAUDE_PLUGIN_ROOT}/hooks/si.sh" track <topic>` prints a topic's notes that way, each followed by its track record in square brackets: how often it came up in a request, was corrected and was re-checked. `track repo` does the same for this repo's own notes, `track` for all. Take the lines from there and show the record with them.

If the user asked about a period of time ("this week", "since November", "lately"), this is the wrong skill: use the digest skill, which answers from the change log.

If the user asked about one tool or topic ("what have you saved about the gateway"), answer only that: the lines of the matching file or files in full, any repo-only lines on the topic, and one closing line saying what else exists ("Also saved: 3 notes in n8n.md, 2 skills"). Skip steps 3 to 6 and the settings, and state no cap: it is in the settings file, which this short answer does not read. In the closing line count only what the plugin wrote: a file in the rules folder that does not start with the plugin's first line is the user's own, not a saved note. A note belongs to the topic when its own scope names that tool or repo. Leave out notes about another system that merely share a word with it: a Kubernetes rule about the billing service is not a note about the billing-jobs repo, and offering it as "also relevant" blurs the scope the notes are kept in. The topic may be another repo ("what have you saved about orders-api"): look its folder up in `~/.claude/self-improve/repos.list` and show the fact lines of its `CLAUDE.local.md`, together with any lines about it in the managed files.

Otherwise give the full view:

1. List each file in `~/.claude/rules/` (on Windows, `%USERPROFILE%\.claude\rules`) that starts with `<!-- managed by self-improve -->`, with its number of fact lines out of the cap. The cap is 30 unless `~/.claude/self-improve/settings.md` sets another `cap`. If the user named a tool, show that file's lines in full; otherwise show the three most recent lines per file.
   Topics the plugin keeps out of the session until needed are in `~/.claude/self-improve/notes/`, in the same format: list them in the same way, each marked "loaded when needed". `~/.claude/rules/self-improve-index.md` is the plugin's index of them, not a notes file.
2. If the current repo has a `CLAUDE.local.md`, show its fact lines. Other repos may keep their own notes too: `~/.claude/self-improve/repos.list` holds one folder per line. Add one line per other repo with its number of fact lines, e.g. `orders-api: 6 notes (in <folder>/CLAUDE.local.md)`.
3. List the skills this plugin created or fixed, from `~/.claude/self-improve/log.md`.
4. Show the last 10 lines of the log.
5. From the state file `~/.claude/rules/self-improve-state.md`, if it exists: the workflows under "Done once" (each becomes a skill the next time it is asked for), and when the next notes check and weekly look back are due.
6. Whether saving is on: say so if the reminder on this prompt says saving is paused for this session or switched off for this repo, and list every `no_save` repo from the settings file.
7. Claude Code's own memory for this repo, in one line: run `bash "${CLAUDE_PLUGIN_ROOT}/hooks/si.sh" own-memory` and report the state and the number of entries ("Claude Code's own memory: on, 3 entries; `/memory` shows them"). Leave the line out when it is off. Do not list its entries: they are not this plugin's.

Close with two lines: the current settings (mode, cap, page refresh, secret guard, weekly look back; "defaults" if there is no settings file), and how to change things: say "undo that" right after a save, name a line to remove, ask for a cleanup, or use the settings skill. `/self-improve:home` gives the short version of all this.

If nothing has been saved yet, say so and mention that the learn-repo skill can write the first notes from the current repository.
