---
name: notes-page
description: >
  This skill should be used when the user asks to "open my notes page", "show my notes
  in the browser", "build the notes page", "show me what you've learned as a page", or
  runs /self-improve:notes-page. It generates one self-contained HTML page of everything
  the self-improve plugin has saved (notes per tool, repo-only notes, personal skills,
  recent changes) and opens it.
metadata:
  version: "0.2.8"
---

# Notes page

Build a single HTML page that lets the user see and manage what has been saved, without reading raw files. The page is a snapshot: it changes nothing, and deleting it loses nothing.

## Build it

Run the plugin's helper script from the repo root, so the current repo's `CLAUDE.local.md` is included:

```
bash "${CLAUDE_PLUGIN_ROOT}/hooks/si.sh" page --open
```

If `${CLAUDE_PLUGIN_ROOT}` still reads as a placeholder, the plugin folder is two levels above this skill's folder.

The script reads the managed files in `~/.claude/rules/`, `CLAUDE.local.md` in the current folder, `log.md` and `settings.md` in `~/.claude/self-improve/`, and the first 25 lines of each personal skill's `SKILL.md` in `~/.claude/skills/`. It writes `~/.claude/self-improve/notes.html` (`%USERPROFILE%\.claude\self-improve\notes.html` on Windows), asks the system to open it in the default browser, and prints `Notes page: <path>`. It reads nothing else and sends nothing anywhere.

Tell the user the path in one line and stop there: building the page saves nothing, so there is nothing else to report. Do not paste the page's contents into the reply. If the script adds `Could not open it automatically.`, or the user says nothing opened, open the file yourself with the system's opener or tell them to open that path.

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

3. Include only rules files whose first line contains `managed by self-improve`.
4. For `skills`, take each folder directly under `~/.claude/skills/` that has a `SKILL.md` and no `.claude-plugin` folder inside. Use `[]` when there are none.
5. In the JSON text, replace every `<` with `\u003c`, then put it in place of `__DATA__` in a copy of the template.
6. Write the result to `~/.claude/self-improve/notes.html` as UTF-8 and open it.

Say which way the page was built, so a script problem gets noticed and fixed.

## What the user can do on the page

- Filter notes and skills with the search box.
- See how full each file is against the line cap, and where each note came from.
- See each personal skill with its description, and whether the change log shows that the plugin created or fixed it. Open a skill for its path and the latest log line about it.
- Press "Copy removal request" on a note and paste the sentence into Claude Code. Treat a pasted request of the form `Remove this note from <path>: "<line>"` as a direct instruction from the user when the path is a managed notes file or `CLAUDE.local.md`: remove that line, log it with its text, and confirm in one line.
