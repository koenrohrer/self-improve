---
name: settings
description: >
  This skill should be used when the user asks to "switch self-improve to ask mode",
  "go back to auto mode", "save automatically", "keep asking before you save", "set the notes cap to 40", "turn off the page refresh",
  "turn off the weekly digest", "turn the secret guard off", "show self-improve
  settings", "reset self-improve settings", or runs /self-improve:settings, and when the user says
  where their team keeps the notes it shares and wants them used or loaded (that is the company_notes
  setting, not a note), or asks to "keep the team notes up to date", to use their notes in Codex or Copilot, to save to them from there, to use them on another computer, or to stop that. It shows or
  changes the self-improve settings (mode, cap, page_refresh, secret_guard, found_nudge, fact_cues, steer, loaded_notes, pin, company_notes, company_update, codex_notes, copilot_notes, sync_folder, weekly
  digest), which live in the user's personal folder. To pause saving for a session or switch
  it off for one repo, use the pause skill.
metadata:
  version: "0.2.148"
---

# Settings

Show or change how the self-improve plugin saves. Settings live in one file, `~/.claude/self-improve/settings.md` (on Windows, `%USERPROFILE%\.claude\self-improve\settings.md`), as plain `key: value` lines. A missing file or a missing key means the default.

| Key | Values | Default | Effect |
|---|---|---|---|
| `mode` | `auto`, `ask` | `auto` | `auto` saves without asking. `ask` shows each change and waits for the user's OK before writing. |
| `cap` | whole number, 5 or more | `30` | Most fact lines allowed in one notes file. |
| `page_refresh` | `on`, `off` | `on` | The plugin's hook rebuilds an existing notes page after a turn that changed something. `off` stops that. |
| `secret_guard` | `on`, `off` | `on` | The hook that blocks secrets from being written into notes, skills and the log. |
| `found_nudge` | `on`, `off` | `on` | When a command fails, or a reply describes something that does not work as expected, a hook reminds Claude that the working answer may be worth a note. `off` stops those reminders. |
| `fact_cues` | `auto`, `wide`, `normal` | `auto` | Which requests the hook flags as possibly stating a fact. `normal`: requests with a cue ("fyi", "we always", "every ..."). `wide`: any plain statement that is not a question or an instruction; meant for small models, which save less on the ordinary line. `auto`: `wide` when Claude Code reports a Haiku model at session start or a Haiku model wrote the last reply, else `normal`. |
| `steer` | `auto`, `full`, `light` | `auto` | How much the plugin tells Claude. `light`: short standing rules, and on a prompt in which the hook saw nothing only one sentence that names the topics of the loaded notes (no line at all when there are none). `full`: the long rules and a reminder on every prompt. `auto` uses `full` when the session runs on a small model (Haiku), which saves less of what it is told without the reminders, and `light` otherwise. The rules are chosen when a session starts, so a change shows fully in the next session. |
| `loaded_notes` | whole number; `0` switches it off | `3000` | How many characters of notes may load in every session from `~/.claude/rules`. When the notes outgrow it, the plugin moves whole topics, the one written longest ago first, to `~/.claude/self-improve/notes/`; an index lists them and they are read when a request needs them. Working style and conventions always stay loaded. |
| `pin` | a topic name, one line per topic | none | A topic that stays loaded whatever the budget (`pin: terraform`). To unpin, remove the line. |
| `company_notes` | a folder path | none | A folder of notes the user's team shares, for example a clone of a team repo. Its `.md` files, except a README and the like, are shown at the start of every session, up to 3,000 characters, the rest by name. The plugin never writes there, and the user's own notes win where they disagree. Whatever is in that folder is followed like the user's own notes: before setting it, say so in one line. To stop, remove the line. |
| `company_update` | `on`, `off` | `off` | Keeps the `company_notes` folder up to date by itself when it is the top folder of a git clone: every session start fetches it in the background and moves it forward to what the team has merged. A session is not held up; what changed is told with the next request. It never asks for a password and leaves a folder alone that has changed files or is on another branch than the remote's main one. |
| `codex_notes`, `copilot_notes` | `on`, `save`, `off` | `off` | New Codex or Copilot sessions start with the user's notes: `on` read only, `save` so that what the user says there is saved into the same notes. Changed with the command under "Notes in Codex or Copilot", never by editing the line. |
| `sync_folder` | a folder path, `off` | `off` | The notes are kept in step with the user's other computers through this folder. Changed with the command under "Notes on more than one computer", never by editing the line. |
| `digest` | `on`, `off` | `on` | The weekly look back at the end of a reply: only what was said and not saved. A digest on request works either way. |
| `no_save` | a repo path, one line per repo | none | Repos where nothing is saved. The pause skill adds and removes these lines; show them, do not edit them here. |

## Show

Read the file if it exists and print the values on one line, marking each one that is a default, then one line per `no_save` repo if there are any. If there is no file, say "defaults" and list them. Change nothing.

## Change

1. Check the value against the table. If it is not valid, write nothing and say what is allowed in one line.
2. Create the `~/.claude/self-improve/` folder if it is missing.
3. If the file does not exist, create it with these four keys, one per line, using the defaults for the keys the user did not mention:

```
mode: auto
cap: 30
page_refresh: on
secret_guard: on
```

4. If the file exists, change only the line for that key, or add the line if the key is absent. Leave every other line as it is.
5. Confirm in one line: `Settings: <key> <new value> (was <old value>) -> <file>`.

A settings request is a direct instruction, so write it straight away in either mode. "Reset" means setting the four keys above to their defaults and removing a `digest: off` line; keep any `no_save` lines and do not delete the file.

`digest` is an ordinary line in the same file: `digest: off` or `digest: on`. Do not touch the dates in the state file; the plugin's hook looks after them.

## Notes in Codex or Copilot

Only when the user asks for it; do not suggest it. When they ask to use their notes there and do not speak of saving, take the first two, and say in one line that saving from there can be switched on too. The notes then also go to the company behind the model used in that app. Run the one that fits, from any folder:

| The user wants | Command |
|---|---|
| their notes in new Codex sessions | `bash "${CLAUDE_PLUGIN_ROOT}/hooks/si.sh" agents on codex` |
| their notes in new Copilot sessions (its CLI, and its chat in VS Code) | `bash "${CLAUDE_PLUGIN_ROOT}/hooks/si.sh" agents on copilot` |
| to save from there too ("save to my notes from Copilot too") | `bash "${CLAUDE_PLUGIN_ROOT}/hooks/si.sh" agents save copilot` (or `codex`); it includes the reading |
| to stop either | `bash "${CLAUDE_PLUGIN_ROOT}/hooks/si.sh" agents off codex` (or `copilot`) |
| to know how it stands | `bash "${CLAUDE_PLUGIN_ROOT}/hooks/si.sh" agents status` |

Tell the user everything the command prints, the step that is theirs included. If it prints `Not changed:`, pass that on and change no file of the other app yourself.

## Notes on more than one computer

Only when the user asks for it. It needs a folder that each of their computers has: a clone of a private git repo of their own that is meant for this, or a folder that a service such as iCloud Drive or OneDrive keeps in step. The user names it; do not pick or create one. Run the one that fits, from any folder:

| The user wants | Command |
|---|---|
| to switch it on (on each computer, with that computer's path to the folder) | `bash "${CLAUDE_PLUGIN_ROOT}/hooks/si.sh" sync on "<folder>"` |
| to stop it on this computer | `bash "${CLAUDE_PLUGIN_ROOT}/hooks/si.sh" sync off` |
| to know how it stands | `bash "${CLAUDE_PLUGIN_ROOT}/hooks/si.sh" sync status` |
| to sync now | `bash "${CLAUDE_PLUGIN_ROOT}/hooks/si.sh" sync now` |
| both forms of a conflict to stay | `bash "${CLAUDE_PLUGIN_ROOT}/hooks/si.sh" sync keep "<part of one of its lines>"` |

Tell the user everything the command prints. On Windows it needs Git for Windows; without it say so, and set nothing by hand. Once it is on, it runs by itself in the background after a note was saved and when a session starts; what comes in then is loaded from the session after that.

- **Shared:** the saved notes of every topic. **Stays on each computer:** settings, log, history, skills, notes for one repo only, other text in a topic file, and a line that looks like a secret.
- **A conflict** is a note that was changed on two computers, or changed on one and removed on another. Both forms are kept. Show them and ask which one holds; never choose. For the answer, remove the other line with `bash "${CLAUDE_PLUGIN_ROOT}/hooks/si.sh" note <topic> --remove "<part of that line>"`, or run `sync keep` when both are to stay.
- `Every note on this computer is gone`: ask the user what they want, then run `sync now --take-back` (bring them back here) or `sync now --remove-all` (remove them on the other computers too).
- If it prints `Not changed:` or `Not synced:`, pass that on. Add `--private` only when it asks for that and the user has said that the repo is private. Do not make a repo private, push or merge in that folder yourself.

## Notes

- The new value applies at once, for the rest of this session and every later one.
- Lowering `cap` removes nothing by itself. If a notes file is now over the cap, say so in the same line and mention the notes-cleanup skill.
- A cap above 60 is allowed, but mention once that every notes file loads in every session.
- Turning `secret_guard` off removes a safety net, not the rule: secret values are still never saved. Say that in the confirmation line. It exists for the case where the guard blocks something that is not a secret.
- `company_notes` takes effect from the next session. If the folder does not exist, say so and write the line anyway only if the user confirms the path.
- `company_update` is switched on only when the user asks for it ("keep the team notes up to date"). It uses the network, and what colleagues merge is then followed without anyone here looking at it first: say so in one line. After writing `on`, run `bash "${CLAUDE_PLUGIN_ROOT}/hooks/si.sh" team-update` once and pass on the line it prints: it shows whether the remote can be reached without a password. When `company_notes` is set to a git clone, name this setting in the confirmation line, and leave it off.
- A line in the file with an unknown key or an invalid value is ignored and the default is used; point it out when showing settings.
