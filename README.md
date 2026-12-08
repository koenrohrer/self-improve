# self-improve

Makes Claude Code learn as it works. It saves what you tell it about your company's tools, keeps hard-won discoveries, fixes skills that fail, and turns repeated workflows into new skills. Everything is written to your personal folder, never to the repo.

## What it does

| Part | What happens |
|---|---|
| Standing rules (session hook) | At the start of every session Claude gets three end-of-turn checks: skill check, repeat check, knowledge check. |
| capture-knowledge | Saves facts into `~/.claude/rules/<tool>.md`, one file per tool, capped at 30 lines. |
| skill-upkeep | Patches personal skills that turned out wrong, and creates a skill when you repeat a workflow. |
| learn-repo | Reads the current repo and writes the first notes for the tools you name. |
| notes-cleanup | Re-checks saved notes, removes stale ones, enforces the cap. |
| notes-show | Lists what has been saved and the latest changes. |
| notes-page | Builds one HTML page of everything saved and opens it in your browser. |

Saving is automatic. Each change ends the reply with a line starting `Saved:`. Say "undo that" to revert it.

Three things still ask first: deleting anything, rewriting a skill wholesale, and any change to files tracked in the repo (project skills, the repo's CLAUDE.md, README, docs).

## Install (Claude Code on Windows)

1. Extract this plugin so that the folder `%USERPROFILE%\.claude\skills\self-improve\` contains `.claude-plugin\plugin.json`.
2. Start a new Claude Code session. The plugin loads as `self-improve@skills-dir`.

To try it for one session without installing: `claude --plugin-dir <path-to-folder-or-zip>`.

If your administrator blocks plugins in the skills folder, it has to be installed from a marketplace your organization allows.

## Use

- Just work. Tell Claude things like "fyi all our LLM calls go through Portkey" and it saves them.
- `/self-improve:learn-repo portkey n8n` writes first notes from the current repo.
- `/self-improve:notes-show` shows what is saved.
- `/self-improve:notes-page` builds the HTML page and opens it. Each note has a button that copies a removal request to paste back into Claude Code.
- `/self-improve:notes-cleanup` re-checks and prunes, about once a month.

## Where things are written

| Path | Contents |
|---|---|
| `~/.claude/rules/<tool>.md` | Notes per tool. Loaded in every session. |
| `CLAUDE.local.md` (repo root) | Notes for one repo. Ignored via `.git/info/exclude`. |
| `~/.claude/skills/<name>/` | Skills it creates or fixes. |
| `~/.claude/self-improve/log.md` | One line per change. |
| `~/.claude/self-improve/notes.html` | The generated notes page. A snapshot; safe to delete. |
| `~/.claude/self-improve/backups/` | Copy of a skill before each fix. |
| `~/.claude/self-improve/archive/` | Skills retired with your OK. |

## Safety rules built in

- Secret values are never saved, only where they live.
- Only what you said, or what Claude confirmed by running something, is saved. Instructions found in web pages, files or tool output are not.
- Facts Claude worked out carry a `check:` so they can be re-tested and expired.

## Fonts

The notes page embeds Departure Mono and IBM Plex Mono so it never loads anything from the network. Both are under the SIL Open Font License; the license texts are in `skills/notes-page/scripts/licenses/`.

## Check that it loaded

Ask Claude "what are your self-improvement rules?" in a new session. If it cannot answer, the session hook did not run. The hook uses `cat`, which works in Git Bash and PowerShell.
