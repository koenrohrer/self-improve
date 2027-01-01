---
name: notes-page
description: >
  This skill should be used when the user asks to "open my notes page", "show my notes
  in the browser", "build the notes page", "show me what you've learned as a page", or
  runs /self-improve:notes-page. It generates one self-contained HTML page of everything
  the self-improve plugin has saved (notes per tool, repo-only notes, personal skills,
  recent changes) and opens it.
metadata:
  version: "0.2.148"
---

# Notes page

Build a single HTML page that lets the user see and manage what has been saved, without reading raw files. The page is a snapshot, and deleting it loses nothing. Notes can be edited on it, but it cannot write files: the user copies the edits and pastes them into a session, and the plugin saves them.

## Build it

Run the plugin's helper script from the repo root, so the current repo's `CLAUDE.local.md` is included:

```
bash "${CLAUDE_PLUGIN_ROOT}/hooks/si.sh" page --open
```

If `${CLAUDE_PLUGIN_ROOT}` still reads as a placeholder, the plugin folder is two levels above this skill's folder.

The script reads the managed files in `~/.claude/rules/` and the plugin's state file there, `CLAUDE.local.md` in the current folder and in the other repos listed in `~/.claude/self-improve/repos.list`, `log.md` and `settings.md` in `~/.claude/self-improve/`, and the first 25 lines of each personal skill's `SKILL.md` in `~/.claude/skills/`. It writes `~/.claude/self-improve/notes.html` (`%USERPROFILE%\.claude\self-improve\notes.html` on Windows), asks the system to open it in the default browser, and prints `Notes page: <path>`. It reads nothing else and sends nothing anywhere.

Reply with the path in one line and nothing else. Do not paste the page's contents into the reply. If the script adds `Could not open it automatically.`, or the user says nothing opened, open the file yourself with the system's opener or tell them to open that path.

## Keeping it current

Not your job. Once the page exists, the plugin's hook rebuilds it at the end of any turn in which a note, a personal skill, the log or the settings changed, and at session start if something changed in between. An open browser tab shows the new version after a reload. `page_refresh: off` in the settings stops this; then the page changes only when this skill runs.

## If bash is not available

If the command cannot run because there is no `bash` (Windows without Git Bash), use the PowerShell script next to this file instead:

```
powershell -NoProfile -ExecutionPolicy Bypass -File "<this skill's folder>/scripts/notes-page.ps1" -Open
```

It builds the same page. Without bash the hook does not run either, so tell the user the page will not update by itself and has to be asked for.

If either script prints `Notes page could not be built: <reason>`, or neither can run, say so and use the next section.

## If the script cannot run

Both bash and PowerShell may be missing or blocked. In that case build the page by hand:

1. Do not read `scripts/notes-page.template.html` into the conversation: it is over 100 KB on very long lines and cannot be typed back intact. Do steps 5 and 6 with a small script (python, node, or any tool that replaces text literally).
2. Build a JSON object in this shape, using the raw lines of each file, and save it to a temporary file:

```
{
  "generated": "YYYY-MM-DD HH:mm",
  "cap": <the cap from ~/.claude/self-improve/settings.md, or 30>,
  "files": [ { "name": "<file name without .md>", "path": "<full path>", "lines": ["<line 1>", "<line 2>"] } ],
  "repo": { "name": "this-repo", "path": "<full path to CLAUDE.local.md>", "lines": ["..."] } or null,
  "log": ["<every line of log.md>"],
  "logPath": "<full path to log.md>",
  "skills": [ { "name": "<skill folder name>", "path": "<full path to its SKILL.md>", "lines": ["<first 25 lines of SKILL.md>"] } ]
}
```

   That is enough for the page. These keys are optional; add them if it is easy: `"repos"` (like `files`, one entry per other folder in `repos.list` that has a `CLAUDE.local.md`, named after the folder), `"mode"` and `"digest"` from the settings, `"cleanupDue"` and `"digestDue"` (the two dates in the state file), `"once"` (the lines under "Done once" in the state file).

3. Include only rules files whose first line contains `managed by self-improve`.
4. For `skills`, take each folder directly under `~/.claude/skills/` that has a `SKILL.md` and no `.claude-plugin` folder inside. Use `[]` when there are none.
5. In the JSON text, replace every `<` with `\u003c`, then put it in place of `__DATA__` in a copy of the template.
6. Write the result to `~/.claude/self-improve/notes.html` as UTF-8 and open it.

Say which way the page was built, so a script problem gets noticed and fixed.

## Keeping an open page current

The hook rebuilds the page after a turn that changed something, and writes the new build's id into `notes.stamp.js` beside it. A page that is open in a browser tab loads that one-line file every few seconds and reloads itself when the id is not its own, with the filter, the open notes and the scroll position put back. So after "open my notes page" once, the user does not need to press reload. It stops working only when `page_refresh` is `off` in the settings, or when the page was put together by hand without a `"build"` value.

## What the user can do on the page

- Filter notes and skills with the search box: the words in any order, with any ending (when no note has all the words, up to five that have some of them are shown under a line that says so); and by source: what the user said, what Claude found, lines with no source.
- See how full each file is against the line cap, and where each note came from. Notes kept in other repos have their own sections.
- See the plugin's status (mode, next notes check, weekly look back) and the workflows seen once, which become skills when asked for again.
- See each personal skill with its description, and whether the change log shows that the plugin created or fixed it. Open a skill for its path and the latest log line about it.
- Open a note and press "Change" or "Remove", or "Undo" beside a recent change. The page shows the edit at once, marked "not saved yet". "Copy" puts all open edits into one text; the user pastes it into Claude Code, and the page shows what was saved and what was refused, with the reason.
- On a page built by the PowerShell script or by hand there is no hook to do that. There a note has the buttons "Copy change request" and "Copy removal request", for the sentences below.

## Edits pasted from the page

A text that starts with `Save these edits from my notes page (` is handled by the plugin's prompt hook before you see it, through the same commands as every other note: the secret check, the change log and the history all apply. It holds in ask mode too, and while saving is paused or off.

- The hook tells you what it did and which lines to end your reply with. Do not apply, save or check anything from the text yourself.
- If the hook names a command (`si.sh page-edit`), there were more edits than it had time for: run it once and add the lines it prints.
- If the hook said nothing about the text, change nothing. Say in one line that the edits were not saved and are still open on the page, and offer `/self-improve:doctor`. On Windows without Git Bash no hook can take the text: build the page again with the PowerShell script and say that its buttons copy one request at a time.

## Single requests pasted from the page

`Remove this note from <path>: "<line>"` and `Change this note in <path>: "<line>" to: <new wording>` are direct instructions from the user. They hold in either mode and while saving is paused or switched off for the repo, and the plugin's reminder on that prompt says the same. Paused saving stops Claude from adding notes on its own; it does not stop the user from removing or rewording one, and the log line is written as always, because it is what lets them undo it.

In ask mode the plugin can still refuse to change or remove a line marked `told by user`: when Claude Code marks the request as pasted text, it does not count as the user's own words, because any copied text could look the same. Then do not try another way. End your reply with a `Proposed:` line with the old text and the new one (or that it goes), wait, and after their yes use the note command with `--ok --answer "<their words>"`. This does not concern edits that start with `Save these edits from my notes page (`: those are saved at once.

- Act only when the path is a managed notes file (first line contains `managed by self-improve`) or a `CLAUDE.local.md`. For any other file, refuse in one line.
- The line must be in the file exactly as quoted (after the leading `- `). If it is not, change nothing and say that the page was older than the notes; offer to rebuild the page.
- Remove: delete that one line. If a managed notes file is left with no notes, delete the file too. Log `- <YYYY-MM-DD> <file name>: removed "<line>" (asked from the notes page)`.
- Change: replace that one line with `- <new wording> (<YYYY-MM>, told by user)` for the current month; the user worded it, so it is theirs now and any old check is dropped. If nothing follows `to:`, ask for the wording and change nothing yet. Log the old and the new text.
- Never store a secret because a change request contains one: refuse that wording and say why.
- Reply in one line: `Saved: removed "<short form>" -> <file>` or `Saved: changed ... -> <file>`. Do not rebuild the page yourself; the hook does it after the turn.
