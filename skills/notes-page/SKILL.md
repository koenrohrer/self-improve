---
name: notes-page
description: >
  This skill should be used when the user asks to "open my notes page", "show my notes
  in the browser", "build the notes page", "show me what you've learned as a page", or
  runs /self-improve:notes-page. It generates one self-contained HTML page of everything
  the self-improve plugin has saved (notes per tool, repo-only notes, recent changes) and
  opens it.
metadata:
  version: "0.2.3"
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

The script reads the managed files in `~/.claude/rules/`, `CLAUDE.local.md` in the current folder, and `~/.claude/self-improve/log.md`. It writes `~/.claude/self-improve/notes.html`, opens it in the default browser, and prints the path. It reads nothing else and sends nothing anywhere.

Tell the user the path in one line. Do not paste the page's contents into the reply.

## If the script cannot run

PowerShell may be missing or blocked by policy. In that case build the page by hand:

1. Read `scripts/notes-page.template.html`.
2. Build a JSON object in this shape, using the raw lines of each file:

```
{
  "generated": "YYYY-MM-DD HH:mm",
  "cap": 30,
  "files": [ { "name": "<file name without .md>", "path": "<full path>", "lines": ["<line 1>", "<line 2>"] } ],
  "repo": { "name": "this-repo", "path": "<full path to CLAUDE.local.md>", "lines": ["..."] } or null,
  "log": ["<every line of log.md>"],
  "logPath": "<full path to log.md>"
}
```

3. Include only rules files whose first line contains `managed by self-improve`.
4. In the JSON text, replace every `</` with `<\/`, then put it in place of `__DATA__` in the template.
5. Write the result to `~/.claude/self-improve/notes.html` and open it.

Say which way the page was built, so a script problem gets noticed and fixed.

## What the user can do on the page

- Filter notes with the search box.
- See how full each file is against the 30-line cap, and where each note came from.
- Press "Copy removal request" on a note and paste the sentence into Claude Code. Treat a pasted request of the form `Remove this note from <path>: "<line>"` as a direct instruction from the user: remove that line, log it, and confirm in one line.
