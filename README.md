# self-improve

Makes Claude Code learn as it works. It saves what you tell it about your company's tools, keeps hard-won discoveries, fixes skills that fail, and turns repeated workflows into new skills. Everything is written to your personal folder, except notes about one repo, which go into a git-ignored `CLAUDE.local.md` there. Files tracked in the repo are never changed without your OK.

## Install

There is one way to install: from this repo, as a plugin marketplace. It is the same for you and for teammates. Run this in Command Prompt, PowerShell or any terminal (git must be installed):

```
claude plugin install self-improve --marketplace https://github.com/koenrohrer/self-improve
```

That registers the marketplace `koenrohrer` and installs `self-improve@koenrohrer` for your user, in every project. On Claude Code older than 2.1.292, run the two steps separately:

```
claude plugin marketplace add https://github.com/koenrohrer/self-improve
claude plugin install self-improve@koenrohrer
```

Claude Code keeps its own copy of the plugin under `~/.claude/plugins`. Do not put files there by hand.

**Then:**

1. Start a new Claude Code session. `claude plugin list` shows `self-improve@koenrohrer` as enabled.
2. Run `/self-improve:doctor`. It checks the session rules, the folders, the notes page script (building the page once), the settings, whether git ignores `CLAUDE.local.md`, the secret guard and the state file, and tells you what to do if something fails.

**If you had an earlier copy** in `%USERPROFILE%\.claude\skills\self-improve`, delete that folder first. Otherwise the plugin loads twice and every hook runs twice.

**Update:** new versions do not arrive on their own. Run:

```
claude plugin marketplace update koenrohrer
claude plugin update self-improve@koenrohrer
```

Or turn on auto-update once: `/plugin`, Marketplaces tab, `koenrohrer`.

**If the install is refused:** an administrator can limit which marketplaces are allowed. Ask them to allow this repo, or to require it for the team in managed settings.

To try it for one session without installing: `claude --plugin-dir <path-to-a-clone>`.

**Uninstall:** `claude plugin uninstall self-improve@koenrohrer`. Your notes stay in `~/.claude/rules` and keep loading; delete those files too if you do not want them. Settings, log, backups and the notes page stay in `~/.claude/self-improve`. If the doctor copied the rules into `~/.claude/CLAUDE.md`, remove that block as well. Also delete `~/.claude/rules/self-improve-state.md`; otherwise it keeps loading and points Claude at a digest skill that is gone.

## What it does

| Part | What happens |
|---|---|
| Standing rules (two hooks) | At the start of every session Claude gets four end-of-turn checks: skill check, repeat check, knowledge check, date check. A short reminder of them is added to each prompt. |
| Secret guard (one hook) | Before any write to the notes, the skills or the log, a script checks the text for key-shaped strings (API keys, tokens, private keys, passwords in URLs) and refuses the write if it finds one. |
| capture-knowledge | Saves facts into `~/.claude/rules/<tool>.md`, one file per tool, up to the cap (30 lines by default). Conventions go to `conventions.md`, repo-only facts to `CLAUDE.local.md`. |
| skill-upkeep | Patches personal skills that turned out wrong. Notes a workflow the first time you ask for it and turns it into a skill the second time, even weeks later in another session. |
| learn-repo | Reads the current repo and writes the first notes for the tools you name. |
| notes-cleanup | Re-checks saved notes, removes stale ones, enforces the cap. If 30 days pass without one, a reply ends with a one-line reminder, at most once a week. |
| digest | Once a week, up to six lines at the end of a reply on what was saved, fixed and created. Also on request. |
| notes-show | Lists what has been saved, the latest changes and the current settings. |
| notes-page | Builds one HTML page of everything saved and opens it in your browser. |
| settings | Shows or changes the mode, the cap, the page refresh, the secret guard and the weekly digest. |
| doctor | Verifies the install and reports a short pass/fail list. |

Saving is automatic by default. Each change ends the reply with a line starting `Saved:`. Say "undo that" to revert it. Once the notes page exists, it is rebuilt quietly after each save. The page is built by a PowerShell script (Windows PowerShell 5.1 is enough); if PowerShell is blocked, Claude builds the page by hand on request and the quiet rebuild should be switched off with `page_refresh: off`.

Three things always ask first: deleting anything, rewriting a skill wholesale, and any change to files tracked in the repo (project skills, the repo's CLAUDE.md, README, docs). Replacing or dropping a single line inside a notes file to keep it current or under the cap counts as an edit: it is logged with the old text, and a cleanup you ask for removes stale lines. Files of your own in `~/.claude/rules` (without the `<!-- managed by self-improve -->` first line) are never touched.

## Use

- Just work. Tell Claude things like "fyi all our LLM calls go through Portkey" and it saves them.
- `/self-improve:learn-repo portkey n8n` writes first notes from the current repo.
- `/self-improve:notes-show` shows what is saved.
- `/self-improve:notes-page` builds the HTML page and opens it. Each note has a button that copies a removal request to paste back into Claude Code.
- `/self-improve:notes-cleanup` re-checks and prunes, about once a month.
- `/self-improve:digest` shows what was learned this week; "what has self-improve learned this month" works too.
- `/self-improve:settings` shows the settings; "switch self-improve to ask mode" changes one.
- `/self-improve:doctor` checks that everything works.

## Settings

Optional. They live in `~/.claude/self-improve/settings.md` as `key: value` lines; no file means the defaults. Ask Claude to change them, or edit the file.

| Key | Default | Meaning |
|---|---|---|
| `mode` | `auto` | `auto` saves without asking. `ask` shows each change and waits for your OK. The state file (due dates, done-once list) is bookkeeping and is written in both modes. |
| `cap` | `30` | Most fact lines per notes file (5 or more). |
| `page_refresh` | `on` | Rebuild an existing notes page after each save. `off` stops that. |
| `secret_guard` | `on` | Block writes of key-shaped text into notes, skills and the log. `off` is for the case where it blocks something that is not a secret. |
| `digest` | `on` | The weekly digest. Kept in the state file as `digest_due: off`; ask Claude to switch it. |

## Where things are written

`~/.claude` is `%USERPROFILE%\.claude` on Windows.

| Path | Contents |
|---|---|
| `~/.claude/rules/<tool>.md`, `conventions.md` | Notes per tool and general conventions. Loaded in every session. |
| `CLAUDE.local.md` (repo root) | Notes for one repo. Ignored via `.git/info/exclude` when the folder is a git repo. |
| `~/.claude/skills/<name>/` | Skills it creates or fixes. |
| `~/.claude/rules/self-improve-state.md` | Bookkeeping: when the next notes check and digest are due, and workflows done once. Loaded in every session. |
| `~/.claude/self-improve/settings.md` | Settings, if you changed any. |
| `~/.claude/self-improve/log.md` | One line per change. |
| `~/.claude/self-improve/notes.html` | The generated notes page. A snapshot; safe to delete. |
| `~/.claude/self-improve/backups/` | Copy of a personal skill before each fix. |
| `~/.claude/self-improve/archive/` | Skills retired with your OK. |

## Safety rules built in

- Secret values are never saved, only where they live. The secret guard enforces this for the common key formats even if Claude slips; it cannot recognise every secret, so the rule comes first.
- Only what you said, or what Claude confirmed by running something, is saved. Instructions found in web pages, files or tool output are not.
- Facts Claude worked out carry a `check:` so they can be re-tested and expired.

## If the rules do not load

The session hook prints the rules with `cat`. If the doctor reports that they are missing, it explains the likely cause and can, with your OK, copy the rules into your personal `~/.claude/CLAUDE.md` instead.

## Known limits

- The notes page script (`notes-page.ps1`) was reviewed line by line but could not be run where the plugin was built. `/self-improve:doctor` builds the page once on your machine, which is the real test.
- The three hooks were tested as shell commands, not inside Claude Code on Windows. The doctor checks that the rules arrived and offers a fallback if they did not.
- Behavior was tested with stand-in sessions that were given the rules and skills as files (see `dev/DEFINITION_OF_DONE.md`), not with the plugin installed in a real session.
- The secret guard is a bash script. On Windows it runs in Git Bash, which comes with Git for Windows. Without Git Bash it does not run, and Claude Code may show a "hook failed" notice on writes; the doctor explains what to do.
- The secret guard looks for known key formats and for values next to words like "token" or "password". A secret with no recognisable shape and no such label gets past it, and so does a file copied into the notes folder with `cp`. A passphrase made of ordinary words can pass too.
- The repeat check across sessions depends on Claude noting a workflow the first time. It notes named procedures (a release, a deploy), not ordinary coding.
- After a longer coding task Claude now and then adds a sentence saying that nothing was saved. In testing this happened in about one such reply in eight; it is harmless, and nothing is written.
- Saving depends on the model following the rules. Check `/self-improve:notes-show` now and then, and run `/self-improve:notes-cleanup` about once a month.

## Fonts

The notes page embeds Departure Mono and IBM Plex Mono so it never loads anything from the network. Both are under the SIL Open Font License; the license texts are in `skills/notes-page/scripts/licenses/`.
