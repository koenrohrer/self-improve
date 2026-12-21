<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/hero-dark.svg">
    <img src="assets/readme/hero-light.svg" width="880" alt="self-improve, a plugin for Claude Code. Claude Code that keeps what you teach it: it saves what you tell it, keeps what it proves, and turns what you repeat into a skill. Below it a bundle of wires runs through five rings: a ring is a notes file and a wire is a note, red for one you stated, a twisted pair for one Claude proved.">
  </picture>
</p>

You tell Claude Code that your team never deploys on a Friday afternoon. Next week, in a new session, you tell it again. **self-improve** is a plugin that ends that: what you say once becomes one line in a notes file, and the next session starts with it.

Everything is written to your personal folder, except notes about one repo, which go into a git-ignored `CLAUDE.local.md` there. Files tracked in the repo are never changed without your OK.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/session-dark.svg">
    <img src="assets/readme/session-light.svg" width="880" alt="A session, shown as two exchanges. Monday. You: fyi we never deploy to production on Fridays after 14:00. Claude: Understood. I'll hold production deploys after 14:00 on Fridays. Saved: no production deploys on Fridays after 14:00, into ~/.claude/rules/azure-pipelines.md. Friday, a new session. You: ship the pricing fix to production. Claude: It is Friday, 15:10. Your rule says no production deploys after 14:00, so the release is prepared and the deploy held.">
  </picture>
</p>

<p align="center"><em>An illustration, with an invented rule. That one <code>Saved:</code> line is all you see. An ordinary request gets no mention of the plugin at all.</em></p>

## Install

There is one way to install: from this repo, as a plugin marketplace. It is the same for you and for teammates. Run this in Command Prompt, PowerShell or any terminal (git must be installed):

```
claude plugin install self-improve --marketplace https://github.com/koenrohrer/self-improve
```

**Then:**

1. Start a new Claude Code session. `claude plugin list` shows `self-improve@koenrohrer` as enabled.
2. Run `/self-improve:doctor`. It checks the session rules, the folders, the notes page (building it once), the settings, whether git ignores `CLAUDE.local.md`, the secret guard, the state file and Claude Code's own memory, and tells you what to do if something fails.

<details>
<summary>Older Claude Code, updating, uninstalling, and an install that is refused</summary>

That registers the marketplace `koenrohrer` and installs `self-improve@koenrohrer` for your user, in every project. On Claude Code older than 2.1.292, run the two steps separately:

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

**Uninstall:** `claude plugin uninstall self-improve@koenrohrer`. Your notes stay in `~/.claude/rules` and keep loading; delete those files too if you do not want them. Settings, log, backups and the notes page stay in `~/.claude/self-improve`. If the doctor copied the rules into `~/.claude/CLAUDE.md`, remove that block as well. Also delete `~/.claude/rules/self-improve-state.md`; otherwise it keeps loading and points Claude at a digest skill that is gone.

</details>

## Three ways in

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/ways-dark.svg">
    <img src="assets/readme/ways-light.svg" width="880" alt="Three ways the plugin learns. You tell it: a rule you state once becomes one line in a notes file, and the next session has it. It works it out: a command fails and Claude finds why, and the cause is saved with a command that proves it. You ask twice: the same routine in two sessions becomes a skill, with your corrections in it.">
  </picture>
</p>

A note is one line, and it names what it applies to, so a rule about Terraform is not applied to anything else. A notes file holds up to 30 of them by default, and the notes check keeps it under that. A note Claude worked out carries the command that proves it, so it can be tested again and dropped when it stops being true. A line you told it is never dropped by a check: when a request needs one, Claude compares it with the repo first, tells you where they differ and asks which holds, and says nothing when they agree. Secret values are never saved, only where they live.

If you would rather be asked first, say "switch self-improve to ask mode": every change is then shown and waits for your yes.

## See what it knows

Ask for the notes page. It is one HTML file on your computer. Every file is a ring and every note a wire that runs through the ring of its file: red for what you said, a twisted pair for what Claude found and proved. Point at a wire to read its note, or type a word to light the wires that match. Open a note and it shows where it came from and gives you a request to paste back to Claude to change or remove it.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/notes-page-dark.png">
    <img src="assets/notes-page-light.png" width="860" alt="The notes page of the plugin. Title: What Claude has learned. 31 notes in 8 files and 4 skills. Below a search field, eight rings in a row, one per file (azure-pipelines, dynatrace, n8n, portkey, terraform, working-style, this repo, n8n-automation), with 31 wires woven through them. Each wire is bright where it runs through the ring of its own file and dark where it passes the others: red for a note the user stated, a twisted pair for one Claude proved. Under each ring is its count, such as 04/30.">
  </picture>
</p>

<p align="center"><em>The notes page shows everything Claude has learned, one wire per note. The notes in this picture are invented.</em></p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/notes-list-dark.png">
    <img src="assets/notes-list-light.png" width="860" alt="The list part of the notes page with one note open. Five wires drop through the ring of the file n8n and end one by one at its notes. The open note says: Webhooks return 401 without the X-Team header, found by Claude in November 2026, proved with a grep command. Below it are three buttons: Copy change request, Copy removal request, Copy note. A column on the left lists the files with the number of notes in each.">
  </picture>
</p>

<p align="center"><em>An open note: who it came from, the command that proves it, and buttons that copy a request to remove or change it.</em></p>

## What you can ask for

| Say or run | What happens |
|---|---|
| "fyi all our LLM calls go through Portkey" | It is saved as a note. You see one `Saved:` line. |
| "undo that" | The last save is taken back. |
| `/self-improve:home` | Where things stand, and what you can say. |
| "what have you saved about the gateway" | The notes on that topic, each line as it stands in its file, so you see which ones you told it and which it worked out. `/self-improve:notes-show` lists everything. |
| "don't save anything this session" | Saving pauses. "Never save in this repo" switches one repo off. An explicit "remember this" still saves that one thing. A note that was still waiting its turn behind another session's is not written after the pause (since 0.2.96); if one was being written at that very moment and is stuck, the answer says it may still be finished (0.2.97). |
| `/self-improve:learn-repo portkey n8n` | First notes for the tools you name, read from the current repo. |
| `/self-improve:learn-reviews` | Proposes notes from what reviewers keep asking for in pull requests. |
| `/self-improve:notes-page` | The page above. |
| `/self-improve:notes-cleanup` | Checks saved notes again and removes the stale ones, about once a month. |
| `/self-improve:share-notes` | Offers your team the notes a colleague would need too, on a branch of the team's notes; a line you share is marked in your notes, so when the team later corrects it, your copy takes the team's word (0.2.110). Tell Claude once where the team's folder is ("our team's shared notes are in ~/team-notes, use them"); the reply confirms with a `Settings:` line. |
| `/self-improve:doctor` | Checks that the install works on your machine. |

That is a selection. [The reference](docs/reference.md) has all fifteen skills, the hooks behind them, every setting and every file the plugin writes.

In a long session, when Claude Code compacts the conversation, the plugin has the summary keep what you said and whether it was saved, and at your first request afterwards Claude saves what it had only acknowledged. Since 0.2.106 that also works on a small model: Haiku saved 16 of 16 such rules, where it saved none before (experiments 157 to 159; [what is not covered](docs/limits.md)).

A note for one repo lives in that repo's `CLAUDE.local.md`, kept out of git through `.git/info/exclude`; your `.gitignore` is never touched. Since 0.2.107 that also holds when the helper cannot run and Claude writes the file by hand: a small model left git unclean in 15 of 36 such sessions before, seven of them by editing a tracked `.gitignore`, and in 0 of 36 with the two sentences the skill now has (experiments 160 to 162, the first two of which released nothing; [the whole account](docs/limits.md)).

Since 0.2.108 the look back also finds what Claude worked out: a command that failed and then worked in a later try (the tests need a build first, lint needs its config), proposed as a found-by-Claude note for you to accept. Two days after a look back, the first attempt at each such task was right 35 times of 36 with it and 13 of 36 without (experiment 171, Haiku, Sonnet and Opus); 2 of 12 look backs also proposed a rule made from one run's bad date, and a token typed into a command was never shown or saved.

Since 0.2.109 that look back also comes by itself. Once a week the plugin already ended a reply with a digest and three things you said and did not save, but only in a week in which something was saved; now a week with nothing saved gets the short look back alone, including the commands Claude worked out, and a week with nothing to find gets nothing. Two days later the first attempt at each such task was right 20 of 24 times with it and 8 of 24 without (experiment 173, the declared second attempt after experiment 172 found the same, 21 against 4, but failed its own check on quiet weeks). Since 0.2.111, in auto mode the short look back saves what it finds instead of waiting for an answer, and says how to undo it ("undo 2"): with a user who only said "thanks", the first attempt two days later was right 31 of 36 times, against 9 of 36 when it listed and waited (experiment 182). In ask mode it still lists and waits.

Since 0.2.114 new Codex and Copilot sessions can start with your notes too, read only and only after you ask: say "use my notes in Codex". It is built from their documents and checked by script, not yet run in those apps ([limits](docs/limits.md)).

## What it was put through

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/evidence-dark.svg">
    <img src="assets/readme/evidence-light.svg" width="880" alt="Every experiment run so far, each planned and committed before it ran, drawn as rows of small rings in the order they were run. The wire runs through the rings of the experiments that changed the plugin, about one in three, and around the ones that changed nothing. Below it are the numbers of sessions, scripted turns and script checks.">
  </picture>
</p>

The plugin was run through eight scripted weeks of work, 32 shorter rounds, six tasks of a public benchmark and a hundred and ninety-three controlled experiments, more than 13,900 turns, on Claude Sonnet 5.5 and Claude Haiku 5.5, with two rounds and sixteen experiments on Claude Opus 5.5 and one experiment, of 36 turns, on Claude Fable 5.2. The work ranged from platform operations and code review to technical writing, customer support and cost reports. [`evals/`](evals/README.md) reports every result, starting with where it fails.

About two experiments in three changed nothing. That is the method doing its work: a change goes into the plugin only when a plan written and committed beforehand says the result calls for it. The steps are in [`dev/RELEASING.md`](dev/RELEASING.md), and a script checks every release in the git history against them.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/board-dark.svg">
    <img src="assets/readme/board-light.svg" width="880" alt="What it changes: the same tasks, with a feature and without it. A fix it found is right on the first attempt two days later: 35 of 36 with, 13 of 36 without. Rules said in a long session are saved after Claude Code compacts it, on a small model: 16 of 16 against 0 of 16. A subagent that starts without your rules follows them: 6 of 6 against 0 of 6. An outdated rule is caught before it is used, lines right: 80 of 80 against 54 of 80. A pinned topic is applied though the request does not name it: 16 of 16 against 4 of 16. Repo notes written by hand stay out of git, on a small model: 36 of 36 against 21 of 36. Below that: a fact you state is saved, 60 of 60; one-offs kept as a rule, 0 of 62; ask mode waits for your yes, 36 of 36.">
  </picture>
</p>

<p align="center"><em>Each pair is one experiment: the plugin with the feature against the same plugin without it (experiments 171, 159, 48, 134, 143 and 162, in the order shown).</em></p>

What it learned in one repo carries over to the next: 121 of 144 conventions were used there, up from 57 percent before 0.2.88. A request you repeat became a skill with your corrections in it 19 times of 19 in the latest scripted week; over all eight weeks, three met the bar set for it.

Where it is still weak: with many topics, a note that is not loaded is easily missed when the request names neither the tool nor the subject, most of all on a small model. Naming the tool helps, and pinning a topic fixes it. All of this was measured in scripted sessions; it has not yet been run on Windows or in a real Claude Code session. [What was tested, and the known limits](docs/limits.md) has every count.

On Windows the helper has been checked by simulation on Linux, not yet on a Windows machine: where the files live, Windows line ends, and since 0.2.93 a settings file saved with a byte-order mark in front. Those checks are listed with the limits too.

## Safety

- What you say about yourself is saved as an instruction ("No direct sun in activity suggestions, strictly"). When the reason you give is about your health, body, family, beliefs or money, the reason is left out. Every save shows as a `Saved:` line, "undo that" removes it, and "don't save personal things" is itself saved and followed.
- Secret values are never saved, only where they live. The secret guard enforces this for the common key formats even if Claude slips, for a file written with a tool and for a shell command that writes into the notes, also through a variable that holds the folder (since 0.2.94); it cannot recognise every secret or follow every shell trick, so the rule comes first. Measured on a public dataset of credentials in other people's code, the guard catches about half of them ([details](evals/guard/README.md)). Since 0.2.103 and 0.2.104 it also catches a secret written down the way an assistant would note it ("Dynatrace API token for metric ingest, prod tenant: x", "the Vault token for staging is x"). Counted on lines that other sessions wrote, not the guard's author: of 205 lines that note a credential it stops 200, where 0.2.102 stopped about one in nine, and 100 of the 102 whose value is a UUID; of 241 lines that note an identifier and no secret (a tenant id, a fingerprint, a vault's name) it refuses none, of 245 lines about a UUID that is an id it refuses 8, and of 242 notes about credentials none (experiments 149 to 153). The [limits page](docs/limits.md) has what it still misses.
- Only what you said, or what Claude confirmed by running something, is saved. Instructions found in web pages, files or tool output are not.
- Facts Claude worked out carry a `check:` so they can be re-tested and expired.
- The look back reads the session transcripts Claude Code keeps on your computer, and only when you ask for it. It takes your own messages and, since 0.2.108, the shell commands of Claude's that failed and then worked; it leaves out replies and other tool output, replaces anything key-like, skips repos where saving is off, and sends nothing anywhere.

## More

- [Reference](docs/reference.md): every part, the settings, where files are written, how it sits next to Claude Code's own memory.
- [What was tested, and the known limits](docs/limits.md).
- [`evals/`](evals/README.md): every result, starting with where it fails.
- [`CHANGELOG.md`](CHANGELOG.md): what each version changed and the evidence for it.
- [`dev/RELEASING.md`](dev/RELEASING.md) and [`dev/PRINCIPLES.md`](dev/PRINCIPLES.md): how a change gets into the plugin.

## Licences

The plugin is MIT (`LICENSE`), so it can be used at work. Nothing in the repository depends on material with a non-commercial licence. The evals use two public datasets, CredData and SkillsBench, both Apache 2.0; neither is included, and each write-up says how to fetch it. One earlier finding came from PrefEval (CC BY-NC 4.0); the rounds that read it were removed, and [`evals/prefs/`](evals/prefs/README.md) says what was measured.

## Fonts

The notes page embeds two typefaces so it never loads anything from the network. Strand, the one made of parallel wires, was drawn for this project by [`dev/strand_font.py`](dev/strand_font.py) and is under the same MIT license. IBM Plex Mono is under the SIL Open Font License; its license text is in `plugin/skills/notes-page/scripts/licenses/`. The pictures on this page use the same two, drawn as outlines by [`dev/readme_art.py`](dev/readme_art.py).
