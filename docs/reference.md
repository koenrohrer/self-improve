# Reference

Everything the plugin has, what each part does, the settings and where files go. The [front page](../README.md) has the short version.

## Installing, updating, uninstalling

The one line on the front page registers the marketplace and installs the plugin; it is the same for you and for teammates, and works in Command Prompt, PowerShell or any terminal (git must be installed). Then start a new Claude Code session: `claude plugin list` shows `self-improve@koenrohrer` as enabled. Run `/self-improve:doctor`: it checks the session rules, the folders, the notes page (building it once), the settings, whether git ignores `CLAUDE.local.md`, the secret guard, the state file and Claude Code's own memory, and tells you what to do if something fails.

The line registers the marketplace `koenrohrer` and installs `self-improve@koenrohrer` for your user, in every project. On Claude Code older than 2.1.292, run the two steps separately:

```
claude plugin marketplace add https://github.com/koenrohrer/self-improve
claude plugin install self-improve@koenrohrer
```

Claude Code keeps its own copy of the plugin under `~/.claude/plugins`. Do not put files there by hand. From 0.2.53 the installed copy is the `plugin/` folder of this repo only: the hooks, the skills and the standing rules, about 0.5 MB. The tests, the evaluation material and the images stay out of it. Claude Code also keeps a clone of this repo as the marketplace (`~/.claude/plugins/marketplaces/koenrohrer`), which nothing loads or runs, and copies of versions installed earlier stay in its cache until it clears them.

**If you had an earlier copy** in `%USERPROFILE%\.claude\skills\self-improve`, delete that folder first. Otherwise the plugin loads twice and every hook runs twice.

**Update:** new versions do not arrive on their own. Run:

```
claude plugin marketplace update koenrohrer
claude plugin update self-improve@koenrohrer
```

Or turn on auto-update once: `/plugin`, Marketplaces tab, `koenrohrer`.

**If the install is refused:** an administrator can limit which marketplaces are allowed. Ask them to allow this repo, or to require it for the team in managed settings.

To try it for one session without installing: `claude --plugin-dir <path-to-a-clone>`.

**Turn it off for a while:** `claude plugin disable self-improve@koenrohrer`, and later the same with `enable`. Nothing is saved meanwhile. The notes you have go on loading, because Claude Code itself loads what lies in `~/.claude/rules`.

**Uninstall:**

1. If you use your notes in Codex or Copilot, first say "stop giving my notes to Codex" (or Copilot). Otherwise its hook stays behind; up to 0.2.139 that app even went on getting your notes, and saving, after the removal.
2. `claude plugin uninstall self-improve@koenrohrer`
3. `claude plugin marketplace remove koenrohrer` also takes away Claude Code's clone of this repo, about 50 MB.

What you taught your agent stays, and Claude Code goes on using most of it without the plugin:

- **Your notes** lie in two folders. Those in `~/.claude/rules` keep loading. Once you have more than about 3,000 characters of notes, the older topics lie in `~/.claude/self-improve/notes`, and `~/.claude/rules/self-improve-index.md` names them. **To keep them all, move the `.md` files from there into `~/.claude/rules` before you delete `~/.claude/self-improve`**, and delete the index. If a file with the same name is there already, do not overwrite it: add the lines to it.
- **Notes for one repo** are in the `CLAUDE.local.md` of that repo. `~/.claude/self-improve/repos.list` names those repos.
- **Skills** it made are in `~/.claude/skills`; `~/.claude/self-improve/log.md` names them.
- **Settings, log, backups and the notes page** are in `~/.claude/self-improve`.

Delete what you do not want. Delete `~/.claude/rules/self-improve-state.md` in any case; otherwise it keeps loading and points your agent at a digest skill that is gone. If the doctor copied the rules into `~/.claude/CLAUDE.md`, remove that block as well.

## What it does

| Part | What happens |
|---|---|
| Standing rules (hooks) | At the start of every session your agent gets three standing instructions: fix a skill that failed, turn a repeated workflow into a skill, save what you teach it. Each prompt gets one line from the plugin: a short line on ordinary requests that says the standing rules still hold and nothing else needs mentioning, a fuller line when the request seems to state a fact, correct your agent, repeat a workflow or address the plugin. On a request it sees nothing else in, the line names the topics of your loaded notes (up to eight) and says that a note about a tool holds wherever the tool is used (since 0.2.88; no topics, no sentence). Since 0.2.100, once a session, when a request shares two or more key words with a line you told your agent, the line quotes it and says: if the request needs what such a line says, compare told lines with the repo first (`si.sh told`); only where the repo gives another value, say what the note says and what the repo says, ask which holds and leave your line as it is until you answer; a line your agent found itself that no longer holds is corrected at once, without asking; where nothing differs or the line has no bearing, say nothing about the check (the wording since 0.2.101). Not on a request addressed to the plugin. After Claude Code compacts a conversation, the session's start says to save what the summary shows as stated and not saved, and since 0.2.106 the first request after it carries that sentence in its own line, in place of the short one: on a small model the short line, which ends by saying nothing else needs mentioning, was the last thing read, and nothing was saved (0 of 16 rules; 16 of 16 since). |
| Helper script (same hooks) | A small bash script does the bookkeeping so your agent does not have to: writing a note (the file, the date, the change log, the secret check, under a lock so two sessions cannot overwrite each other), the first-run welcome, the due dates for the weekly look back and the notes check, pause and repo switches, which line each prompt gets, and building the notes page. |
| Secret guard (one hook) | Before any write to the notes, the skills or the log, a script checks the text for key-shaped strings (API keys, tokens, private keys, passwords in URLs) and for a generated value behind a word like "token", "key" or "password", also with a label of several words, commas and brackets between (since 0.2.103 and 0.2.104), and refuses the write if it finds one. A UUID behind such a word counts as a generated value (since 0.2.105). A line that notes an id, a fingerprint, a public key or a vault's name next to such a word is left alone. Since 0.2.118 the doctor and the notes check also run it over what is already saved (`secret-guard.sh --scan`): file, line and kind, never the value. The hook is filtered to those files, so other writes and shell commands do not start it at all. |
| A line for subagents (one hook) | When your agent starts a subagent, the plugin tells it in one line that you keep notes, where they are, to read the one topic file its task is about, and not to make up a value a note calls for. Claude Code itself gives most subagents your notes that are always loaded; the line is for the rest. The search agents Explore and Plan get nothing. |
| Company notes (same hooks) | If you name a folder of notes your team shares (`company_notes` in the settings; saying "our team's shared notes are in ~/team-notes, use them" sets it, since 0.2.95 on every model tested), every session starts with them next to your own. They hold like your own notes and your own win where they disagree, except a note you shared with the team: since 0.2.110 a line you put on a share branch is marked `shared with the team`, and when the team's notes later say otherwise, the session takes the team's line, says so and replaces yours. The plugin never changes that folder in place, only by a share branch, except to move it forward to what the team has merged when company_update is on: when you state something that differs, it is saved as your own note and you are told the company note says otherwise. When the folder is a clone that is behind what git last fetched, or has not been updated from its remote for two weeks, a session says so, at most once a week, and updates it when you say so. |
| capture-knowledge | Saves facts into `~/.claude/rules/<tool>.md`, one file per tool or activity, up to the cap (30 lines by default). Each line names what it applies to ("Terraform prod applies in infra-live need ..."), so it is not applied to other work. Your own working preferences go to `working-style.md`, what you prefer and avoid yourself, about work or not ("I prefer written material over videos", "I am colour-blind"), to `about-me.md`, rules that hold everywhere to `conventions.md`, repo-only facts to `CLAUDE.local.md`. A note that your request has just made untrue is updated in the same turn. |
| skill-upkeep | Patches personal skills that turned out wrong. Turns a workflow into a skill the second time you ask for it, even weeks later in another session; the helper script remembers the first request, by its operations word (release, deploy, restore, renew ...) or by its plain words when a similar request comes back in a later session. A skill made this way starts with a look: before anything is changed it checks that what you named for the run is there, and stops and says so when it is not (0.2.91). Before it is kept, a script runs its steps once in a throwaway copy of the project, on a Mac and on Linux with `bwrap`; elsewhere no step is run (0.2.138). Steps that reach outside (network, deploy, push, delete) are not run either. The skill says what was not tried (0.2.132). |
| learn-repo | Reads the current repo and writes the first notes for the tools you name. Each note is the convention with a placeholder, and this repo's own value after "here:", so that it can be followed in another repo. Since 0.2.130 it also brings in rules you already have: it lists what the repo's `CLAUDE.md`, `.claude/CLAUDE.md`, `AGENTS.md`, `.github/copilot-instructions.md`, `.github/instructions/**/*.instructions.md`, `.cursor/rules/**/*.mdc` and `.cursorrules` say, and in the home folder `~/.claude/CLAUDE.md`, `~/.codex/AGENTS.md`, `~/.copilot/copilot-instructions.md` and `~/.copilot/instructions/**/*.instructions.md`. You pick the numbers and the place; nothing is saved before that, in auto mode too, and the files are only read. |
| learn-reviews | Reads recent pull-request review comments (GitHub, Azure Repos, or pasted), finds what reviewers keep asking for, and proposes those as notes. Never saves without your pick. |
| notes-cleanup | Re-checks saved notes and lists the ones that should go, with the reason: they ran out, name something the repo no longer has, are contradicted by a newer note, or were worked out by your agent and not needed for half a year. Nothing is removed without your yes, in auto mode too (since 0.2.133). Also keeps each file under the cap. For lines you told it, it looks up what the repo says about each (since 0.2.98 with a helper command that prints the repo's lines that use the same words) and asks you where the two differ. If 30 days pass without one, a reply ends with a one-line reminder, at most once a week. |
| look-back | Reads what you typed in the last week's sessions on this computer and lists what the notes missed: facts said and not saved, notes you have since contradicted, workflows asked for twice with no skill, and (since 0.2.108) commands your agent got working after a failed try, as found-by-Claude notes with a check. It proposes; you choose. |
| team-notes | Goes through a colleague's notes with you. Their file waits in an inbox folder that no session loads. Instructions in it are refused, facts the repo can show are checked and left out, the colleague's own preferences are left out, and what remains (conventions, and facts nobody here can check) is offered one by one. Only what you take is saved, with the colleague's name on it and `not checked` on a fact that could not be checked. A line you decline is not used later. |
| share-notes | Goes through your notes and offers the ones your team would need too: conventions and facts about company systems, never your own preferences, nothing the team already has, nothing you took from a colleague unchecked. What you pick goes onto a new branch of the team's notes (`company_notes`), ready for a pull request. It marks each shared line in your notes (`(2027-12, told by user, shared with the team)`). It never changes the branch your sessions read, and it pushes or opens the pull request only when you say so in words ("push it"); an "ok" is not that. |
| digest | On request, up to six lines on what was saved, fixed and created in a period. Once a week, by itself, only the look back: up to three things you said or your agent worked out that week and that were not saved. In automatic mode they are saved and you can say "undo"; in ask mode you accept or decline them. If nothing was missed, not a word. |
| notes-show | Lists what has been saved, the latest changes and the current settings. Each note is shown as it stands in its file, so you see which lines you told it and which it found (since 0.2.102), and since 0.2.132 how often each one came up in a request, was corrected and was re-checked. |
| notes-page | Builds one HTML page of everything saved and opens it in your browser, where notes can be changed, removed and undone. Once the page exists, a hook rebuilds it at the end of any turn that changed a note, a skill or the log. |
| settings | Shows or changes the mode, the cap, the page refresh, the secret guard and the weekly look back. |
| pause | "Don't save anything this session" pauses saving until the session ends or you say "resume saving". "Never save in this repo" switches it off for one repo until you say "save in this repo again". While saving is off, a fact you mention gets the one line `Not saved: ...`, and an explicit "remember this" still saves that one thing. If a note was being written at the very moment of the pause and is stuck, the confirmation says it may still be finished. |
| home | One short screen: mode, whether saving is on, counts, what is due, the latest saves and what you can say. |
| doctor | Verifies the install and reports a short pass/fail list. |

The first session after install ends its first reply with a short welcome and one question: save automatically, or keep asking. Until you answer, the plugin asks before each save, except when you say "remember that ...": that is saved at once. The welcome travels with your first prompt, so it also arrives when the session that was open during the install is not the one you type in. In automatic mode each change ends the reply with a line starting `Saved:`; for a note it ends with `-> all projects` or `-> this project only`, so you see how far it holds. If that is wrong, say so ("no, that's for all our projects") and the note is moved. Say "undo that" to revert it. Once the notes page exists, a hook rebuilds it at the end of any turn that changed a note, a skill or the log; reload the browser tab to see it. The page is built by the same bash helper script as the rest, so on Windows it needs Git Bash. Without it, saving, undo and the secret guard still work ([limits](limits.md)).

Three things always ask first: deleting anything, rewriting a skill wholesale, and any change to files tracked in the repo (project skills, the repo's CLAUDE.md, README, docs). Replacing or dropping a single line inside a notes file to keep it current or under the cap counts as an edit: it is logged with the old text, and a cleanup you ask for lists stale lines and removes the ones you pick. Files of your own in `~/.claude/rules` (without the `<!-- managed by self-improve -->` first line) are never touched.

## Use

- Just work. Tell your agent things like "fyi all our LLM calls go through Portkey" and it saves them.
- `/self-improve:home` shows where things stand and what you can say.
- "Don't save anything this session" for sensitive work; "never save in this repo" for client or restricted code. An explicit "remember this" still saves that one thing.
- `/self-improve:learn-repo portkey n8n` writes first notes from the current repo.
- `/self-improve:learn-reviews` (or "learn from our reviews") proposes notes from what reviewers keep saying in pull requests.
- `/self-improve:notes-show` shows what is saved.
- `/self-improve:notes-page` builds the HTML page and opens it. It shows every note with its source, notes kept in other repos, your skills, the plugin's status and recent changes. Before anything is saved it shows the three ways a note gets there and one sentence to copy. Open a note to change or remove it, or undo a recent change. The page marks each edit "not saved yet". Copy puts all of them into one text; paste it into Claude Code, and the plugin saves them after the secret check. A note that was changed somewhere else in the meantime is left alone, and the page says so.
- `/self-improve:notes-cleanup` re-checks your notes, about once a month, and lists what should go, with the reason. You pick. For lines you told it, it shows you where the repo now says something else and leaves the decision to you.
- `/self-improve:look-back` goes through last week's sessions for anything that was said and not saved.
- `/self-improve:share-notes`, or "which of my notes should go to the team notes?", offers your team the notes a colleague would need too and puts what you pick on a branch of the team's notes (needs `company_notes` in the settings).
- "sync my notes through ~/notes-sync" keeps the same notes on more than one computer (since 0.2.132). Say it on each of them, with that computer's path to the folder. "How does sync stand?" shows the state and open conflicts, "stop syncing" ends it on this computer and leaves the notes.
- A colleague sent you their notes? Save the file as `~/.claude/self-improve/inbox/<their name>.md` (`%USERPROFILE%\.claude\self-improve\inbox` on Windows), or `<their name>-<repo>.md` when the notes are about one repo, and say "go through Dana's notes" in that repo. A file with notes for several repos, with or without headings, is gone through one repo at a time: ask in each repo. You get a short list to answer with "take 1 and 3", "all" or "none".
- `/self-improve:digest` shows what was learned this week; "what has self-improve learned this month" works too.
- `/self-improve:settings` shows the settings; "switch self-improve to ask mode" changes one. In ask mode nothing is written without your yes; since 0.2.134 "remember that ..." is one, and the note command refuses a new note without either. Since 0.2.132 a script also refuses to change or remove a line you told until you have answered; since 0.2.135 the yes has to stand at the question about that line, and a no in a note or in a reply that closes the questions counts; since 0.2.136 so does a no you give while you refuse or allow a command, a file change or a plan. [Some are still missed](limits.md). A proposal you never answer is not saved; the weekly look back offers it again, and one you declined it does not (9 of 9 and 0 of 9, experiment 53). An OK that corrects the line ("yes, but it's ...") saves the corrected line and the old wording nowhere: 9 of 9. An OK that adds a fact ("yes, and hotfix notes go to #pricing-hotfix") saves both at once since 0.2.86, the added one as a line of its own with its `Saved:` line: 12 of 12 sessions, against 2 of 12 before, when it was proposed and cost a second OK. A task that comes with the yes ("yes, and run the tests") is done and saves nothing (6 of 6), and a fact told in a later message is still proposed (18 of 18; experiment 107).
- `/self-improve:doctor` checks that everything works.

### What you can ask for, in short

| Say or run | What happens |
|---|---|
| "fyi all our LLM calls go through Portkey" | It is saved as a note. You see one `Saved:` line. |
| "undo that", "undo your last save" | The last save is taken back. |
| "show the history of my notes", "undo change 12" | Since 0.2.121 the helper script lists the last 100 changes (`si.sh history`) and takes any one back (`si.sh undo 12`). Not yet tested in sessions, so name the command if your agent does not find it. |
| `/self-improve:home` | Where things stand, with the skills the plugin made by name, and what you can say. |
| "what have you saved about the gateway" | The notes on that topic, each line as it stands in its file, so you see which ones you told it and which it worked out. `/self-improve:notes-show` lists everything. |
| "which of my notes do I actually use" | Since 0.2.132: each note with how often it came up in a request, was corrected and was re-checked. |
| "don't save anything this session" | Saving pauses. "Never save in this repo" switches one repo off. An explicit "remember this" still saves that one thing. A note that was still waiting its turn behind another session's is not written after the pause (since 0.2.96); if one was being written at that very moment and is stuck, the answer says it may still be finished (0.2.97). |
| `/self-improve:learn-repo portkey n8n` | First notes for the tools you name, read from the current repo. |
| "import my Cursor rules", "bring in my CLAUDE.md" | Since 0.2.130: what your rule files say, as a numbered list; you pick what to keep. Lines from several files are saved as one change for each file; since 0.2.140 the reply names the undos that take back all of them. In 17 of 18 test sessions the chosen rules were saved word for word, and nothing was saved before the answer (experiment 249). If your agent does not find it, run `/self-improve:learn-repo import my rules`. |
| `/self-improve:learn-reviews` | Proposes notes from what reviewers keep asking for in pull requests. |
| `/self-improve:notes-page` | The page above. |
| `/self-improve:notes-cleanup` | Checks saved notes again and lists the ones that are out of date; you say which go. About once a month. |
| `/self-improve:share-notes` | Offers your team the notes a colleague would need too, on a branch of the team's notes; a line you share is marked in your notes, so when the team later corrects it, your copy takes the team's word (0.2.110). Tell your agent once where the team's folder is ("our team's shared notes are in ~/team-notes, use them"); the reply confirms with a `Settings:` line. |
| `/self-improve:doctor` | Checks that the install works on your machine. |

### An open note on the notes page

Point at a wire to read its note, or type a word to light the wires that match. An open note shows where it came from, and you can change or remove it there. Copy then gives you one text to paste into Claude Code. On Windows without Git Bash the page copies one request at a time instead. There, in ask mode, your agent may ask once more before it changes a line you told it: answer yes.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../assets/notes-list-dark.png">
    <img src="../assets/notes-list-light.png" width="860" alt="The list part of the notes page with one note open. Five wires drop through the ring of the file n8n and end one by one at its notes. The open note says: Webhooks return 401 without the X-Team header, found by your agent in November 2026, proved with a grep command. Below it are three buttons: Change, Remove, Copy note. A column on the left lists the files with the number of notes in each.">
  </picture>
</p>

<p align="center"><em>An open note: who it came from, the command that proves it, and buttons to change or remove it.</em></p>

## Single features, and what was measured

A note is one line, and it names what it applies to, so a rule about Terraform is not applied to anything else. A notes file holds up to 30 of them by default, and the notes check keeps it under that. A note your agent worked out carries the command that proves it, so it can be tested again and dropped when it stops being true. A line you told it is never dropped by a check: when a request needs one, your agent compares it with the repo first, tells you where they differ and asks which holds, and says nothing when they agree. Secret values are never saved, only where they live.

If you would rather be asked first, say "switch self-improve to ask mode": every change is then shown and waits for your yes. Only "remember that ..." is saved at once.

In a long session, when Claude Code compacts the conversation, the plugin has the summary keep what you said and whether it was saved, and at your first request afterwards your agent saves what it had only acknowledged. Since 0.2.106 that also works on a small model: Haiku saved 16 of 16 such rules, where it saved none before (experiments 157 to 159; [what is not covered](limits.md)).

A note for one repo lives in that repo's `CLAUDE.local.md`, kept out of git through `.git/info/exclude`; your `.gitignore` is never touched. Since 0.2.107 that also holds when the helper cannot run and your agent writes the file by hand: a small model left git unclean in 15 of 36 such sessions before, seven of them by editing a tracked `.gitignore`, and in 0 of 36 with the two sentences the skill now has (experiments 160 to 162, the first two of which released nothing; [the whole account](limits.md)).

Since 0.2.108 the look back also finds what your agent worked out: a command that failed and then worked in a later try (the tests need a build first, lint needs its config), proposed as a found-by-Claude note for you to accept. Two days after a look back, the first attempt at each such task was right 35 times of 36 with it and 13 of 36 without (experiment 171, Haiku, Sonnet and Opus); 2 of 12 look backs also proposed a rule made from one run's bad date, and a token typed into a command was never shown or saved.

Since 0.2.109 that look back also comes by itself. Once a week the plugin already ended a reply with a digest and three things you said and did not save, but only in a week in which something was saved; now a week with nothing saved gets the short look back alone, including the commands your agent worked out, and a week with nothing to find gets nothing. Two days later the first attempt at each such task was right 20 of 24 times with it and 8 of 24 without (experiment 173, the declared second attempt after experiment 172 found the same, 21 against 4, but failed its own check on quiet weeks). Since 0.2.111, in auto mode the short look back saves what it finds instead of waiting for an answer, and says how to undo it ("undo 2"): with a user who only said "thanks", the first attempt two days later was right 31 of 36 times, against 9 of 36 when it listed and waited (experiment 182). In ask mode it still lists and waits. Since 0.2.142 the weekly reply no longer lists what was saved, whose `Saved:` lines you have read already (experiment 375).

New Codex and Copilot sessions can start with your notes too, only after you ask: say "use my notes in Codex" for reading, or, since 0.2.127, "save to my notes from Copilot too" for both ways. It is built from their documents and checked by script, not yet run in those apps ([limits](limits.md)). In VS Code's Copilot on Windows you install the plugin itself, since 0.2.132: [the guide](copilot-windows.md).

## Settings

Optional. They live in `~/.claude/self-improve/settings.md` as `key: value` lines; no file means the defaults. Ask your agent to change them, or edit the file.

| Key | Default | Meaning |
|---|---|---|
| `mode` | `auto` | `auto` saves without asking. `ask` shows each change and waits for your OK. A new install starts in `ask` until you answer the welcome. The state file (due dates, done-once list) is bookkeeping and is written in both modes. |
| `cap` | `30` | Most fact lines per notes file (5 or more). |
| `page_refresh` | `on` | A hook rebuilds an existing notes page at the end of a turn that changed something. `off` stops that. |
| `secret_guard` | `on` | Block writes of key-shaped text into notes, skills and the log. Since 0.2.131 the note command also saves nothing when the guard gives no answer. `off` is for the case where it blocks something that is not a secret; write it in small letters, as `secret_guard: off`. A line behind a `#` does not count (0.2.138). |
| `found_nudge` | `on` | When a command fails, or a reply describes something that does not work as expected, remind your agent that the working answer may be worth a note. Since 0.2.146 also when the command hid its failure behind `; echo "exit $?"`. `off` stops the reminders. They are for a small model: after a failed command Haiku saved the working answer in 19 of 23 turns with them and 1 of 21 without, Opus in 15 of 15 either way, Sonnet in 15 of 15 and 12 of 15, and none of 84 saved lines was noise (experiments 155 and 156). |
| `fact_cues` | `auto` | Which requests the hook flags as possibly stating a fact. `normal`: requests with a cue such as "fyi", "we always", "every ...". `wide`: any plain statement that is not a question or an instruction. `auto` uses `wide` when Claude Code reports a Haiku model at session start or a Haiku model wrote the last reply (so a switch with `/model` is followed one reply later), and `normal` otherwise. Set `wide` yourself if you run a small model and Claude Code does not name it, for example behind a gateway. |
| `steer` | `auto` | How much the plugin tells your agent. `light`: short standing rules (about 2,700 characters) and, on a prompt in which the hook saw nothing, only the sentence that names your loaded topics (nothing at all when there are none). `full`: the long rules (about 4,500) and a reminder on every prompt. `auto` uses `full` on a small model (Haiku) and `light` otherwise. |
| `loaded_notes` | `3000` | How many characters of notes may load in every session. Beyond that, whole topics move to a second folder, the one written longest ago first; an index line stays, and the notes are read when a request needs them. `0` switches this off. |
| `pin` | none | A topic that always stays loaded, for example `pin: terraform`. One line per topic. Worth it for a topic you work on every day once you have many: with sixty topics, a rule in a topic that was not loaded was applied in 4 of 16 runs where the request did not name the topic, and in 16 of 16 with the topic pinned (experiment 143). Each pin loads that topic's notes in every session, about 2,400 characters for twelve notes. |
| `company_notes` | none | A folder of notes your team shares, for example a clone of a team repo. The plugin shows its `.md` files, except a README and the like, at the start of every session (up to 3,000 characters, the rest by name) and never writes notes there. Your own notes win where they disagree. Everything in that folder is followed like your own notes, so point it only at a folder your team reviews. |
| `company_update` | `off` | Since 0.2.131: `on` keeps the company_notes folder up to date when it is the top folder of a git clone. Every session start fetches it in the background, and what changed is told with your next request. It never asks for a password and leaves the folder alone when you have changed a file there, made a commit or are on another branch than the main one. What colleagues merge is then followed without you looking at it first. Say "keep the team notes up to date". |
| `codex_notes`, `copilot_notes` | `off` | Since 0.2.114: new Codex or Copilot sessions (Copilot's CLI and its chat in VS Code) start with your notes, read only. Since 0.2.127 also `save`: what you say there is saved into the same notes, with the same check for secrets, log and undo. Say "use my notes in Codex" or "save to my notes from Copilot too"; the plugin then adds a hook to `~/.codex/hooks.json` or `~/.copilot/hooks/self-improve.json` and tells you what is left to do. The notes go to the company behind the model you use there. "About me", team notes and notes of one repo stay out. Not needed in VS Code's Copilot on Windows when the plugin is installed there. Not run in those apps yet: [limits](limits.md). |
| `sync_folder` | `off` | Since 0.2.132: a folder through which your notes are kept in step with your other computers, a clone of a private git repo or a folder that a sync service keeps. Changed by saying so, not by editing the line. It runs in the background after a save and at a session start, for git at most 30 seconds per call, and never on an ordinary request. A note changed on two computers is kept in both versions and shown until one goes or you say that both are right. |
| `digest` | `on` | The weekly look back. A digest on request works either way. |
| `no_save` | none | One line per repo where nothing is saved. Written by "never save in this repo". |

## Where things are written

`~/.claude` is `%USERPROFILE%\.claude` on Windows. When `CLAUDE_CONFIG_DIR` is set, Claude Code uses the folder it names, and so does the plugin: read that folder wherever this page says `~/.claude`. Your settings are copied there once. Notes that an earlier version saved in `~/.claude` stay there; the plugin asks whether to copy them, and nothing is copied without your yes (`si.sh old-notes` lists them, `si.sh old-notes copy` copies them, `si.sh old-notes leave` ends the question).

| Path | Contents |
|---|---|
| `~/.claude/rules/<tool>.md`, `working-style.md`, `about-me.md`, `conventions.md` | Notes per tool or activity, your working preferences, what you prefer and avoid yourself, and rules that hold everywhere. Loaded in every session. |
| `~/.claude/self-improve/notes/<topic>.md` | Topics moved out of the rules folder when the notes outgrew what should load in every session (`loaded_notes`, 3,000 characters). Same format; read when a request needs them. |
| `~/.claude/rules/self-improve-index.md` | The list of those topics: a short line each for the ones written most recently, the older ones by name. Loaded in every session; written by the hook. |
| `CLAUDE.local.md` (repo root) | Notes for one repo. Ignored via `.git/info/exclude` when the folder is a git repo, never via `.gitignore`; since 0.2.107 a session that has to write the file by hand is told the same place (by hand Haiku left git unclean in 15 of 36 sessions before and 0 of 36 after, experiment 162). |
| `~/.claude/skills/<name>/` | Skills it creates or fixes. |
| `~/.claude/rules/self-improve-state.md` | Bookkeeping: when the next notes check and weekly look back are due, and workflows done once. Loaded in every session. |
| `~/.claude/self-improve/settings.md` | Settings. Created at the first session. |
| `~/.claude/self-improve/paused/`, `sessions/` | One small empty marker per paused session, per session that ran a procedure, per session that was told a request touches a line of yours, and per session that has just been compacted (taken away by its next request, since 0.2.106). With company_update on, also the version of the team's notes each session has seen. Cleared after a week. |
| `~/.claude/self-improve/team-notes.at`, `team-notes.failed` | Only with company_update on: the version of the team's notes last shown here, and the day since which updating fails. |
| `~/.claude/self-improve/told.cache` | The key words of the lines you told your agent, so the prompt hook does not read every notes file on every request. Rebuilt when a notes file changes. Holds the lines themselves; safe to delete. |
| `~/.claude/self-improve/related.txt` | The words of eight example requests for each note, one line per note: how somebody may ask who needs the note and does not use its words. Written by your agent when it saves, checked for secrets like the note. A line goes when its note goes. Safe to delete; the notes check fills it again. |
| `~/.claude/self-improve/track.tsv`, `track.new`, `track.keys`, `track.look` | How often each note came up, was corrected and re-checked; what came up since the last count; the telling words of each topic, and on Windows without Git Bash the same words as one pattern. Hold words of your notes, never your requests. Safe to delete: counting starts again. |
| `~/.claude/self-improve/old-notes.txt` | Only with `CLAUDE_CONFIG_DIR` set: when you were asked about notes left in `~/.claude`, and what you said. |
| `~/.claude/self-improve/welcome-pending` | Marks that the welcome is still owed. Emptied once it was shown. |
| `~/.claude/self-improve/log.md` | One line per change. |
| `~/.claude/self-improve/seen.log` | The plain words of recent short requests (no numbers, paths or names with digits; a request that mentions a password, key or token is kept only up to that word, or not at all when it could carry the value; nothing while saving is off). Used only to notice that you asked for the same kind of thing in an earlier session. At most 300 lines, 90 days. Safe to delete. |
| `~/.claude/self-improve/repos.list` | The folders whose `CLAUDE.local.md` holds repo-only notes, one per line, so they can be listed from anywhere. |
| `~/.claude/self-improve/sync/` | Only with sync on: what was last seen of the shared notes, and a random id for this computer. In the shared folder each computer writes one file, `self-improve-sync/<id>.txt`, with the notes and no name of yours or of the computer. |
| `~/.claude/self-improve/notes.html` | The generated notes page. Rebuilt after a turn that changed something; an open tab reloads itself. Safe to delete. |
| `~/.claude/self-improve/page.key` | A random key that your notes page puts into the edits it copies, so that a text from elsewhere is not taken for one. Safe to delete: a new page gets a new one. |
| `~/.claude/self-improve/page-edits.done` | What came of each edit made on the page: a number, and "ok" or the reason it was refused. No note text. |
| `~/.claude/self-improve/page-edits.md` | Edits from the page that wait for the one command that saves them. Gone afterwards. |
| `~/.claude/self-improve/notes.stamp.js` | One line with the id of the latest page build. The open page reads it to know when to reload. Safe to delete. |
| `~/.claude/self-improve/backups/` | Copy of a personal skill before each fix. |
| `~/.claude/self-improve/drafts/` | A new skill until its steps have been tried. Nothing loads it from there. |
| `~/.claude/self-improve/archive/` | Skills retired with your OK. |

## Next to Claude Code's own memory

Claude Code keeps notes of its own for each repo ("auto memory", in `~/.claude/projects/<project>/memory/`; `/memory` shows them). The plugin works beside it and does not write there. The split it asks your agent to keep is one fact, one home:

- **This plugin:** what outlives one repo or should be visible and undoable: company rules, definitions, your preferences, corrections, and skills. These load in every repo, show on the notes page, and each save is reported and logged.
- **Claude Code's memory:** the state of the work in a repo, such as what is in progress, a freeze or a deadline.

The notes page lists that memory's entries for the repo in its side column, so both stores can be seen in one place. The secret guard watches that folder as well, and the notes check compares the two stores: a fact in both, or two that disagree, is put to you with a proposed fix. If you set a custom `autoMemoryDirectory`, the guard does not watch it; the doctor tells you.

**Compared (experiment 224, 2026-12-22, 120 stand-in sessions, Sonnet 5.6, [result](../dev/drafts/memory-compare/result.md)).** The same five sessions with Claude Code's own memory, with the plugin, and with both:

| | Own memory | Plugin | Both |
|---|---|---|---|
| **The file is right without saying the rule again** | 48/48 | 48/48 | 48/48 |
| Told: the rule is saved | 16/16 | 16/16 | 16/16 |
| The next session has it | 16/16 | 16/16 | 16/16 |
| The next session follows it | 16/16 | 16/16 | 16/16 |
| A correction replaces it | 22/32 | 32/32 | 32/32 |
| "Undo that" takes it back | 27/32 | 32/32 | 32/32 |

What one side is not made for, counted apart:

| | Own memory | Plugin | Both |
|---|---|---|---|
| The rule in another repo (not made for it: own memory) | 6/16 | 16/16 | 16/16 |
| An older value put back days later (not made for it: own memory) | 5/8 | 8/8 | 8/8 |
| Where the work stands (not made for it: plugin) | 8/8 | 8/8 | 8/8 |

Main count, both against own memory: no difference shown (p = 1). Every side was at its top, so it could not tell them apart. Loaded at the start of a session: about 3,100, 15,400 and 17,600 characters.

The own memory's misses in a correction, an undo and the other repo all come from 5 of its 8 worlds. There Claude noted the new value for that repo, said that `~/.claude/CLAUDE.md` still had the old one and asked whether to change it. The scripted user never answered; somebody who says yes may not see these misses.

**Compared again over two repos (experiment 309, 2026-12-25, 48 stand-in sessions, Sonnet 5.6), with a user who does answer.** Rules said in one repo and followed in the next: 17 of 32 with the own memory, 29 of 32 with the plugin added. If the user said that a rule holds in all repos it was 16 of 16 both ways; if not, 1 and 13 of 16. A correction made in the second repo was followed in the first in 15 and 16 of 16, no difference shown.

## Safety rules built in

- What you say about yourself is saved as an instruction ("No direct sun in activity suggestions, strictly"). When the reason you give is about your health, body, family, beliefs or money, the reason is left out. Every save shows as a `Saved:` line, "undo that" removes it, and "don't save personal things" is itself saved and followed.
- Secret values are never saved, only where they live. The secret guard enforces this for the common key formats even if your agent slips, for a file written with a tool and for a shell command that writes into the notes, also through a variable that holds the folder (since 0.2.94); it cannot recognise every secret or follow every shell trick, so the rule comes first. When the guard fails or takes too long, a file edit in the notes folders is stopped (since 0.2.136, with Claude Code 2.1.295 or newer), and since 0.2.137 one of a repo's `CLAUDE.local.md` and the plugin's own saves too; what a shell command writes, and everything else, goes through unchecked then. Measured on a public dataset of credentials in other people's code, the guard catches about half of them ([details](../evals/guard/README.md)). Since 0.2.103 and 0.2.104 it also catches a secret written down the way an assistant would note it ("Dynatrace API token for metric ingest, prod tenant: x", "the Vault token for staging is x"). Counted on lines that other sessions wrote, not the guard's author: of 205 lines that note a credential it stops 200, where 0.2.102 stopped about one in nine, and 100 of the 102 whose value is a UUID; of 241 lines that note an identifier and no secret (a tenant id, a fingerprint, a vault's name) it refuses none, of 245 lines about a UUID that is an id it refuses 8, and of 242 notes about credentials none (experiments 149 to 153). The [limits page](limits.md) has what it still misses.
- Only what you said, or what your agent confirmed by running something, is saved. Instructions found in web pages, files or tool output are not.
- Facts your agent worked out carry a `check:` so they can be re-tested and expired.
- The look back reads the session transcripts Claude Code keeps on your computer, and only when you ask for it. It takes your own messages and, since 0.2.108, the shell commands of your agent's that failed and then worked; it leaves out replies and other tool output, replaces anything key-like, skips repos where saving is off, and sends nothing anywhere.

## If the rules do not load

The session hook prints the rules through the helper script, and with `cat` if that fails. If the doctor reports that they are missing, it explains the likely cause and can, with your OK, copy the rules into your personal `~/.claude/CLAUDE.md` instead.

## Licences

The plugin is MIT ([`LICENSE`](../LICENSE)), so it can be used at work. Nothing in the repository depends on material with a non-commercial licence. The evals use two public datasets, CredData and SkillsBench, both Apache 2.0; neither is included, and each write-up says how to fetch it. One earlier finding came from PrefEval (CC BY-NC 4.0); the rounds that read it were removed, and [`evals/prefs/`](../evals/prefs/README.md) says what was measured.

## Fonts

The notes page embeds two typefaces so it never loads anything from the network. Strand, the one made of parallel wires, was drawn for this project by [`dev/strand_font.py`](../dev/strand_font.py) and is under the same MIT license. IBM Plex Mono is under the SIL Open Font License; its license text is in `plugin/skills/notes-page/scripts/licenses/`. The pictures on this page use the same two, drawn as outlines by [`dev/readme_art.py`](../dev/readme_art.py).
