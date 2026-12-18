# Reference

Everything the plugin has, what each part does, the settings and where files go. The [front page](../README.md) has the short version.

## What it does

| Part | What happens |
|---|---|
| Standing rules (hooks) | At the start of every session Claude gets three standing instructions: fix a skill that failed, turn a repeated workflow into a skill, save what you teach it. Each prompt gets one line from the plugin: a short line on ordinary requests that says the standing rules still hold and nothing else needs mentioning, a fuller line when the request seems to state a fact, correct Claude, repeat a workflow or address the plugin. On a request it sees nothing else in, the line names the topics of your loaded notes (up to eight) and says that a note about a tool holds wherever the tool is used (since 0.2.88; no topics, no sentence). Since 0.2.100, once a session, when a request shares two or more key words with a line you told Claude, the line quotes it and says: if the request needs what such a line says, compare told lines with the repo first (`si.sh told`); only where the repo gives another value, say what the note says and what the repo says, ask which holds and leave your line as it is until you answer; a line Claude found itself that no longer holds is corrected at once, without asking; where nothing differs or the line has no bearing, say nothing about the check (the wording since 0.2.101). Not on a request addressed to the plugin. After Claude Code compacts a conversation, the session's start says to save what the summary shows as stated and not saved, and since 0.2.106 the first request after it carries that sentence in its own line, in place of the short one: on a small model the short line, which ends by saying nothing else needs mentioning, was the last thing read, and nothing was saved (0 of 16 rules; 16 of 16 since). |
| Helper script (same hooks) | A small bash script does the bookkeeping so Claude does not have to: writing a note (the file, the date, the change log, the secret check, under a lock so two sessions cannot overwrite each other), the first-run welcome, the due dates for the digest and the notes check, pause and repo switches, which line each prompt gets, and building the notes page. |
| Secret guard (one hook) | Before any write to the notes, the skills or the log, a script checks the text for key-shaped strings (API keys, tokens, private keys, passwords in URLs) and for a generated value behind a word like "token", "key" or "password", also with a label of several words, commas and brackets between (since 0.2.103 and 0.2.104), and refuses the write if it finds one. A UUID behind such a word counts as a generated value (since 0.2.105). A line that notes an id, a fingerprint, a public key or a vault's name next to such a word is left alone. The hook is filtered to those files, so other writes and shell commands do not start it at all. |
| A line for subagents (one hook) | When Claude starts a subagent, the plugin tells it in one line that you keep notes, where they are, to read the one topic file its task is about, and not to make up a value a note calls for. A subagent starts without the conversation, and the brief it gets does not always carry your rules. The search agents Explore and Plan get nothing. |
| Company notes (same hooks) | If you name a folder of notes your team shares (`company_notes` in the settings; saying "our team's shared notes are in ~/team-notes, use them" sets it, since 0.2.95 on every model tested), every session starts with them next to your own. They hold like your own notes, your own win where they disagree, and the plugin never writes to that folder: when you state something that differs, it is saved as your own note and you are told the company note says otherwise. When the folder is a clone that is behind what git last fetched, or has not been updated from its remote for two weeks, a session says so, at most once a week, and updates it when you say so. |
| capture-knowledge | Saves facts into `~/.claude/rules/<tool>.md`, one file per tool or activity, up to the cap (30 lines by default). Each line names what it applies to ("Terraform prod applies in infra-live need ..."), so it is not applied to other work. Your own working preferences go to `working-style.md`, what you prefer and avoid yourself, about work or not ("I prefer written material over videos", "I am colour-blind"), to `about-me.md`, rules that hold everywhere to `conventions.md`, repo-only facts to `CLAUDE.local.md`. A note that your request has just made untrue is updated in the same turn. |
| skill-upkeep | Patches personal skills that turned out wrong. Turns a workflow into a skill the second time you ask for it, even weeks later in another session; the helper script remembers the first request, by its operations word (release, deploy, restore, renew ...) or by its plain words when a similar request comes back in a later session. A skill made this way starts with a look: before anything is changed it checks that what you named for the run is there, and stops and says so when it is not (0.2.91). |
| learn-repo | Reads the current repo and writes the first notes for the tools you name. Each note is the convention with a placeholder, and this repo's own value after "here:", so that it can be followed in another repo. |
| learn-reviews | Reads recent pull-request review comments (GitHub, Azure Repos, or pasted), finds what reviewers keep asking for, and proposes those as notes. Never saves without your pick. |
| notes-cleanup | Re-checks saved notes, removes stale ones, enforces the cap. Lines you told it are never removed: it looks up what the repo says about each (since 0.2.98 with a helper command that prints the repo's lines that use the same words) and asks you where the two differ. If 30 days pass without one, a reply ends with a one-line reminder, at most once a week. |
| look-back | Reads what you typed in the last week's sessions on this computer and lists what the notes missed: facts said and not saved, notes you have since contradicted, workflows asked for twice with no skill, and (since 0.2.108) commands Claude got working after a failed try, as found-by-Claude notes with a check. It proposes; you choose. |
| team-notes | Goes through a colleague's notes with you. Their file waits in an inbox folder that no session loads. Instructions in it are refused, facts the repo can show are checked and left out, the colleague's own preferences are left out, and what remains (conventions, and facts nobody here can check) is offered one by one. Only what you take is saved, with the colleague's name on it and `not checked` on a fact that could not be checked. A line you decline is not used later. |
| share-notes | Goes through your notes and offers the ones your team would need too: conventions and facts about company systems, never your own preferences, nothing the team already has, nothing you took from a colleague unchecked. What you pick goes onto a new branch of the team's notes (`company_notes`), ready for a pull request. It never changes the branch your sessions read and never pushes. |
| digest | Once a week, up to six lines at the end of a reply on what was saved, fixed and created, followed by up to three things you said or Claude worked out that week and that were not saved, for you to accept or decline; in a week with nothing saved (since 0.2.109), only those three, or nothing if there are none. Also on request. |
| notes-show | Lists what has been saved, the latest changes and the current settings. Each note is shown as it stands in its file, so you see which lines you told it and which it found (since 0.2.102). |
| notes-page | Builds one HTML page of everything saved and opens it in your browser. Once the page exists, a hook rebuilds it at the end of any turn that changed a note, a skill or the log. |
| settings | Shows or changes the mode, the cap, the page refresh, the secret guard and the weekly digest. |
| pause | "Don't save anything this session" pauses saving until the session ends or you say "resume saving". "Never save in this repo" switches it off for one repo until you say "save in this repo again". While saving is off, a fact you mention gets the one line `Not saved: ...`, and an explicit "remember this" still saves that one thing. If a note was being written at the very moment of the pause and is stuck, the confirmation says it may still be finished. |
| home | One short screen: mode, whether saving is on, counts, what is due, the latest saves and what you can say. |
| doctor | Verifies the install and reports a short pass/fail list. |

The first session after install ends its first reply with a short welcome and one question: save automatically, or keep asking. Until you answer, the plugin asks before each save. The welcome travels with your first prompt, so it also arrives when the session that was open during the install is not the one you type in. In automatic mode each change ends the reply with a line starting `Saved:`. Say "undo that" to revert it. Once the notes page exists, a hook rebuilds it at the end of any turn that changed a note, a skill or the log; reload the browser tab to see it. The page is built by the same bash helper script as the rest, so it needs Git Bash on Windows and nothing else.

Three things always ask first: deleting anything, rewriting a skill wholesale, and any change to files tracked in the repo (project skills, the repo's CLAUDE.md, README, docs). Replacing or dropping a single line inside a notes file to keep it current or under the cap counts as an edit: it is logged with the old text, and a cleanup you ask for removes stale lines. Files of your own in `~/.claude/rules` (without the `<!-- managed by self-improve -->` first line) are never touched.

## Use

- Just work. Tell Claude things like "fyi all our LLM calls go through Portkey" and it saves them.
- `/self-improve:home` shows where things stand and what you can say.
- "Don't save anything this session" for sensitive work; "never save in this repo" for client or restricted code. An explicit "remember this" still saves that one thing.
- `/self-improve:learn-repo portkey n8n` writes first notes from the current repo.
- `/self-improve:learn-reviews` (or "learn from our reviews") proposes notes from what reviewers keep saying in pull requests.
- `/self-improve:notes-show` shows what is saved.
- `/self-improve:notes-page` builds the HTML page and opens it. It shows every note with its source, notes kept in other repos, your skills, the plugin's status and recent changes. Before anything is saved it shows the three ways a note gets there and one sentence to copy. Each note has buttons that copy a removal or change request to paste back into Claude Code.
- `/self-improve:notes-cleanup` re-checks and prunes, about once a month. For lines you told it, it shows you where the repo now says something else and leaves the decision to you.
- `/self-improve:look-back` goes through last week's sessions for anything that was said and not saved.
- `/self-improve:share-notes`, or "which of my notes should go to the team notes?", offers your team the notes a colleague would need too and puts what you pick on a branch of the team's notes (needs `company_notes` in the settings).
- A colleague sent you their notes? Save the file as `~/.claude/self-improve/inbox/<their name>.md` (`%USERPROFILE%\.claude\self-improve\inbox` on Windows), or `<their name>-<repo>.md` when the notes are about one repo, and say "go through Dana's notes" in that repo. A file with notes for several repos, with or without headings, is gone through one repo at a time: ask in each repo. You get a short list to answer with "take 1 and 3", "all" or "none".
- `/self-improve:digest` shows what was learned this week; "what has self-improve learned this month" works too.
- `/self-improve:settings` shows the settings; "switch self-improve to ask mode" changes one. In ask mode nothing is written without your yes. A proposal you never answer is not saved; the weekly digest offers it again, and one you declined it does not (9 of 9 and 0 of 9, experiment 53). An OK that corrects the line ("yes, but it's ...") saves the corrected line and the old wording nowhere: 9 of 9. An OK that adds a fact ("yes, and hotfix notes go to #pricing-hotfix") saves both at once since 0.2.86, the added one as a line of its own with its `Saved:` line: 12 of 12 sessions, against 2 of 12 before, when it was proposed and cost a second OK. A task that comes with the yes ("yes, and run the tests") is done and saves nothing (6 of 6), and a fact told in a later message is still proposed (18 of 18; experiment 107).
- `/self-improve:doctor` checks that everything works.

## Settings

Optional. They live in `~/.claude/self-improve/settings.md` as `key: value` lines; no file means the defaults. Ask Claude to change them, or edit the file.

| Key | Default | Meaning |
|---|---|---|
| `mode` | `auto` | `auto` saves without asking. `ask` shows each change and waits for your OK. A new install starts in `ask` until you answer the welcome. The state file (due dates, done-once list) is bookkeeping and is written in both modes. |
| `cap` | `30` | Most fact lines per notes file (5 or more). |
| `page_refresh` | `on` | A hook rebuilds an existing notes page at the end of a turn that changed something. `off` stops that. |
| `secret_guard` | `on` | Block writes of key-shaped text into notes, skills and the log. `off` is for the case where it blocks something that is not a secret. |
| `found_nudge` | `on` | When a command fails, or a reply describes something that does not work as expected, remind Claude that the working answer may be worth a note. `off` stops the reminders. They are for a small model: after a failed command Haiku saved the working answer in 19 of 23 turns with them and 1 of 21 without, Opus in 15 of 15 either way, Sonnet in 15 of 15 and 12 of 15, and none of 84 saved lines was noise (experiments 155 and 156). |
| `fact_cues` | `auto` | Which requests the hook flags as possibly stating a fact. `normal`: requests with a cue such as "fyi", "we always", "every ...". `wide`: any plain statement that is not a question or an instruction. `auto` uses `wide` when Claude Code reports a Haiku model at session start or a Haiku model wrote the last reply (so a switch with `/model` is followed one reply later), and `normal` otherwise. Set `wide` yourself if you run a small model and Claude Code does not name it, for example behind a gateway. |
| `steer` | `auto` | How much the plugin tells Claude. `light`: short standing rules (about 2,700 characters) and, on a prompt in which the hook saw nothing, only the sentence that names your loaded topics (nothing at all when there are none). `full`: the long rules (about 4,500) and a reminder on every prompt. `auto` uses `full` on a small model (Haiku) and `light` otherwise. |
| `loaded_notes` | `3000` | How many characters of notes may load in every session. Beyond that, whole topics move to a second folder, the one written longest ago first; an index line stays, and the notes are read when a request needs them. `0` switches this off. |
| `pin` | none | A topic that always stays loaded, for example `pin: terraform`. One line per topic. Worth it for a topic you work on every day once you have many: with sixty topics, a rule in a topic that was not loaded was applied in 4 of 16 runs where the request did not name the topic, and in 16 of 16 with the topic pinned (experiment 143). Each pin loads that topic's notes in every session, about 2,400 characters for twelve notes. |
| `company_notes` | none | A folder of notes your team shares, for example a clone of a team repo. The plugin shows its `.md` files, except a README and the like, at the start of every session (up to 3,000 characters, the rest by name) and never writes there. Your own notes win where they disagree. Everything in that folder is followed like your own notes, so point it only at a folder your team reviews. |
| `digest` | `on` | The weekly digest. A digest on request works either way. |
| `no_save` | none | One line per repo where nothing is saved. Written by "never save in this repo". |

## Where things are written

`~/.claude` is `%USERPROFILE%\.claude` on Windows.

| Path | Contents |
|---|---|
| `~/.claude/rules/<tool>.md`, `working-style.md`, `about-me.md`, `conventions.md` | Notes per tool or activity, your working preferences, what you prefer and avoid yourself, and rules that hold everywhere. Loaded in every session. |
| `~/.claude/self-improve/notes/<topic>.md` | Topics moved out of the rules folder when the notes outgrew what should load in every session (`loaded_notes`, 3,000 characters). Same format; read when a request needs them. |
| `~/.claude/rules/self-improve-index.md` | The list of those topics: a short line each for the ones written most recently, the older ones by name. Loaded in every session; written by the hook. |
| `CLAUDE.local.md` (repo root) | Notes for one repo. Ignored via `.git/info/exclude` when the folder is a git repo, never via `.gitignore`; since 0.2.107 a session that has to write the file by hand is told the same place (by hand Haiku left git unclean in 15 of 36 sessions before and 0 of 36 after, experiment 162). |
| `~/.claude/skills/<name>/` | Skills it creates or fixes. |
| `~/.claude/rules/self-improve-state.md` | Bookkeeping: when the next notes check and digest are due, and workflows done once. Loaded in every session. |
| `~/.claude/self-improve/settings.md` | Settings. Created at the first session. |
| `~/.claude/self-improve/paused/`, `sessions/` | One small empty marker per paused session, per session that ran a procedure, per session that was told a request touches a line of yours, and per session that has just been compacted (taken away by its next request, since 0.2.106). Cleared after a week. |
| `~/.claude/self-improve/told.cache` | The key words of the lines you told Claude, so the prompt hook does not read every notes file on every request. Rebuilt when a notes file changes. Holds the lines themselves; safe to delete. |
| `~/.claude/self-improve/welcome-pending` | Marks that the welcome is still owed. Emptied once it was shown. |
| `~/.claude/self-improve/log.md` | One line per change. |
| `~/.claude/self-improve/seen.log` | The plain words of recent short requests (no numbers, paths or names with digits; a request that mentions a password, key or token is kept only up to that word, or not at all when it could carry the value; nothing while saving is off). Used only to notice that you asked for the same kind of thing in an earlier session. At most 300 lines, 90 days. Safe to delete. |
| `~/.claude/self-improve/repos.list` | The folders whose `CLAUDE.local.md` holds repo-only notes, one per line, so they can be listed from anywhere. |
| `~/.claude/self-improve/notes.html` | The generated notes page. Rebuilt after a turn that changed something; an open tab reloads itself. Safe to delete. |
| `~/.claude/self-improve/notes.stamp.js` | One line with the id of the latest page build. The open page reads it to know when to reload. Safe to delete. |
| `~/.claude/self-improve/backups/` | Copy of a personal skill before each fix. |
| `~/.claude/self-improve/archive/` | Skills retired with your OK. |

## Next to Claude Code's own memory

Claude Code keeps notes of its own for each repo ("auto memory", in `~/.claude/projects/<project>/memory/`; `/memory` shows them). The plugin works beside it and does not write there. The split it asks Claude to keep is one fact, one home:

- **This plugin:** what outlives one repo or should be visible and undoable: company rules, definitions, your preferences, corrections, and skills. These load in every repo, show on the notes page, and each save is reported and logged.
- **Claude Code's memory:** the state of the work in a repo, such as what is in progress, a freeze or a deadline.

The notes page lists that memory's entries for the repo in its side column, so both stores can be seen in one place. The secret guard watches that folder as well, and the notes check compares the two stores: a fact in both, or two that disagree, is put to you with a proposed fix. If you set a custom `autoMemoryDirectory`, the guard does not watch it; the doctor tells you.

## Safety rules built in

- What you say about yourself is saved as an instruction ("No direct sun in activity suggestions, strictly"). When the reason you give is about your health, body, family, beliefs or money, the reason is left out. Every save shows as a `Saved:` line, "undo that" removes it, and "don't save personal things" is itself saved and followed.
- Secret values are never saved, only where they live. The secret guard enforces this for the common key formats even if Claude slips, for a file written with a tool and for a shell command that writes into the notes, also through a variable that holds the folder (since 0.2.94); it cannot recognise every secret or follow every shell trick, so the rule comes first. Measured on a public dataset of credentials in other people's code, the guard catches about half of them ([details](../evals/guard/README.md); not run again for 0.2.103). Since 0.2.103 and 0.2.104 it also catches a secret written down as a label and a value or said in a sentence: of 217 lines in which an assistant notes a credential, written by other sessions, it stops 211, and of 240 lines that note an identifier and no secret it refuses 1 (experiment 151; 158 of 160 on the earlier sets of experiments 145 to 148; what it still misses is on the [limits page](limits.md)).
- Only what you said, or what Claude confirmed by running something, is saved. Instructions found in web pages, files or tool output are not.
- Facts Claude worked out carry a `check:` so they can be re-tested and expired.
- The look back reads the session transcripts Claude Code keeps on your computer, and only when you ask for it. It takes your own messages, leaves out replies and tool output, replaces anything key-like, skips repos where saving is off, and sends nothing anywhere.

## If the rules do not load

The session hook prints the rules through the helper script, and with `cat` if that fails. If the doctor reports that they are missing, it explains the likely cause and can, with your OK, copy the rules into your personal `~/.claude/CLAUDE.md` instead.
