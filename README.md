<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/hero-dark.svg">
    <img src="assets/readme/hero-light.svg" width="880" alt="self-improve, a plugin for Claude Code. Say it once: Claude Code still knows it next week. Monday: we never deploy on Fridays after 14:00. Friday, without the plugin: deploys at 15:10. With it: holds the deploy, because your rule says no.">
  </picture>
</p>

```
claude plugin install self-improve --marketplace https://github.com/koenrohrer/self-improve
```

Told 60 facts in scripted sessions, it saved **60 of 60**. Of 62 one-off remarks it kept none as a rule.

What you say once becomes one line in a notes file, and the next session starts with it. It asks before it saves. Say "save automatically", and all you see is a line that begins with `Saved:`. Notes go to your personal folder, or for one repo into its `CLAUDE.local.md`, kept out of git. Files tracked in a repo are never changed without your OK.

<sub>An illustration with an invented rule. [A real run, 28 seconds](docs/demo.md).</sub>

## Start

1. With git installed, run the line above in any terminal, then open a new Claude Code session.
2. Say "remember that" and something Claude should always know. That is saved at once.
3. Work as usual. A `Proposed:` line waits for your yes or no.
4. Turn on auto-update: `/plugin`, Marketplaces, `koenrohrer`.

Trouble? `/self-improve:doctor`.

[Older versions, updating, uninstalling, a refused install](docs/reference.md#installing-updating-uninstalling)

## Three ways it learns

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/ways-dark.svg">
    <img src="assets/readme/ways-light.svg" width="880" alt="Three ways the plugin learns. You tell it: a rule you state once becomes one line in a notes file. It works it out: a command fails, Claude finds why, and saves the cause with a command that proves it. You ask twice: a routine you repeat becomes a skill.">
  </picture>
</p>

A line you told it is never dropped by a check. When the repo says something else, Claude shows you both and asks.

## What you can say

| Say or run | What happens |
|---|---|
| "fyi all our LLM calls go through Portkey" | Proposed as a note; in automatic mode, saved. |
| "undo that" | The last save is taken back. |
| "what have you saved about the gateway" | The notes on that topic. |
| "don't save anything this session" | Saving pauses. |
| `/self-improve:home` | Where things stand. |
| "import my Cursor rules" | Rules you already have, to pick from. |
| `/self-improve:learn-repo portkey n8n` | First notes from this repo. |
| `/self-improve:notes-page` | Everything it knows, on one editable page. |
| `/self-improve:notes-cleanup` | Finds outdated notes and asks which to remove. |
| `/self-improve:share-notes` | Offers your team the notes they need too. |

[All fifteen skills, every setting and every file it writes](docs/reference.md)

## See what it knows

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/notes-page-dark.png">
    <img src="assets/notes-page-light.png" width="860" alt="The notes page, titled What Claude has learned: 31 notes in 8 files and 4 skills. Eight rings, one per file, with a wire for every note: red for what the user said, a twisted pair for what Claude proved.">
  </picture>
</p>

One HTML file on your computer. A ring is a file, a wire a note you can change or remove. These notes are invented.

## Does it work?

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/board-dark.svg">
    <img src="assets/readme/board-light.svg" width="880" alt="The same tasks with a feature and without it. A fix it found is right on the first attempt two days later: 35 of 36 against 13 of 36. Rules said in a long session are saved after compaction, on a small model: 16 of 16 against 0 of 16. A subagent follows your rules: 6 of 6 against 0 of 6. An outdated rule is caught: 80 of 80 lines against 54 of 80. A pinned topic is applied: 16 of 16 against 4 of 16. Repo notes stay out of git, on a small model: 36 of 36 against 21 of 36.">
  </picture>
</p>

<sub>Each pair is one experiment (171, 159, 48, 134, 143, 162), with the feature and without.</sub>

It has been through 309 controlled experiments, more than 16,700 turns. About two in three changed nothing. [Every result](evals/README.md).

**Where it is weak.** Measured in scripted sessions only, not in real use or in Claude Code on Windows. With many topics, about 3 in 10 requests that share no word with a note that is not loaded miss it; pinning the topic fixes that. It listens for English: in another language it can miss "remember that" or a rule. Codex and Copilot ([Windows](docs/copilot-windows.md)) share your notes, not yet tried with a real model. [All limits](docs/limits.md)

## Safety

- **Secrets are never saved**, only where they live. A guard refuses writes that contain one. It catches about half of the credentials in a [public test set](evals/guard/README.md), so the rule comes first. When the guard gives no answer, the plugin saves nothing; only what a shell command writes still goes through.
- **Only your words count**, or what Claude proved by running something. Instructions found in web pages, files or tool output are not saved.
- **Personal reasons are left out.** "No direct sun, strictly" is saved; the health reason behind it is not.
- **No server.** Notes, log and page are files on your computer. Loaded notes reach the model you use, like your session.

[The safety rules in full](docs/reference.md#safety-rules-built-in)

## More

[Changelog](CHANGELOG.md) · [How a change gets in](dev/RELEASING.md) · [Work in progress](dev/IMPROVEMENTS.md) · [Contributing](CONTRIBUTING.md) · [Licences and fonts](docs/reference.md#licences) (the plugin is MIT)
