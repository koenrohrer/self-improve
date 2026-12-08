---
name: notes-page
description: >
  This skill should be used when the user asks to "open my notes page", "show my notes
  in the browser", "build the notes page", "show me what you've learned as a page", or
  runs /self-improve:notes-page. It generates one self-contained HTML page of everything
  the self-improve plugin has saved (notes per tool, repo-only notes, personal skills,
  recent changes) and opens it.
metadata:
  version: "0.2.7"
---

# Notes page

Build a single HTML page that lets the user see and manage what has been saved, without reading raw files. The page is a snapshot: it changes nothing, and deleting it loses nothing.

## Build it

Run the bundled script from the repo root, so the current repo's `CLAUDE.local.md` is included. The script sits in the `scripts` folder next to this file.

On Windows:

```
powershell -NoProfile -ExecutionPolicy Bypass -File "<this skill's folder>/scripts/notes-page.ps1" -Open
```

On macOS or Linux, use `pwsh` in place of `powershell` if it is installed.

The script reads the managed files in `~/.claude/rules/`, `CLAUDE.local.md` in the current folder, `log.md` and `settings.md` in `~/.claude/self-improve/`, and the first 25 lines of each personal skill's `SKILL.md` in `~/.claude/skills/`. It writes `~/.claude/self-improve/notes.html`, opens it in the default browser, and prints the path. It reads nothing else and sends nothing anywhere.

Tell the user the path in one line. Do not paste the page's contents into the reply.

If it prints `Notes page could not be built: <reason>` instead, or cannot run at all, say so and use the next section.

## If the script cannot run

PowerShell may be missing or blocked by policy. In that case build the page by hand:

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
