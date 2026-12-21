<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/hero-dark.svg">
    <img src="assets/readme/hero-light.svg" width="880" alt="self-improve, a plugin for Claude Code. Say it once: Claude Code still knows it next week. On Monday you say: we never deploy on Fridays after 14:00. Without the plugin Claude deploys that Friday at 15:10. With it, Claude holds the deploy, because your rule says no.">
  </picture>
</p>

```
claude plugin install self-improve --marketplace https://github.com/koenrohrer/self-improve
```

Told 60 facts in scripted sessions, it saved **60 of 60**, and kept 0 of 62 one-off remarks as a rule.

What you say once becomes one line in a notes file, and the next session starts with it. All you see is a line that begins with `Saved:`. Notes go to your personal folder, or for one repo into its `CLAUDE.local.md`, kept out of git. Files tracked in a repo are never changed without your OK.

<sub>The picture is an illustration with an invented rule.</sub>

## Start

1. Run the line above in any terminal (git must be installed), then open a new Claude Code session.
2. Run `/self-improve:doctor`. It checks the install and says what to do if something fails.
3. Work as usual. When you state a rule, it is saved.

[Older versions, updating, uninstalling, a refused install](docs/reference.md#installing-updating-uninstalling)

## Three ways it learns

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/ways-dark.svg">
    <img src="assets/readme/ways-light.svg" width="880" alt="Three ways the plugin learns. You tell it: a rule you state once becomes one line in a notes file. It works it out: a command fails, Claude finds why, and saves the cause with a command that proves it. You ask twice: a routine you repeat becomes a skill.">
  </picture>
</p>

A line you told it is never dropped by a check. When the repo says something else, Claude shows you both and asks. If you want to approve every save, say "switch self-improve to ask mode".

## What you can say

| Say or run | What happens |
|---|---|
| "fyi all our LLM calls go through Portkey" | Saved as a note. |
| "undo that" | The last save is taken back. |
| "what have you saved about the gateway" | The notes on that topic. |
| "don't save anything this session" | Saving pauses. |
| `/self-improve:home` | Where things stand. |
| `/self-improve:learn-repo portkey n8n` | First notes for those tools, from this repo. |
| `/self-improve:notes-page` | Everything it knows, on one page. |
| `/self-improve:notes-cleanup` | Tests old notes again and removes stale ones. |
| `/self-improve:share-notes` | Offers your team the notes they need too. |

[All fifteen skills, every setting and every file it writes](docs/reference.md)

## See what it knows

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/notes-page-dark.png">
    <img src="assets/notes-page-light.png" width="860" alt="The notes page, titled What Claude has learned: 31 notes in 8 files and 4 skills. Eight rings, one per file, with a wire for every note running through the ring of its file: red for what the user said, a twisted pair for what Claude proved.">
  </picture>
</p>

One HTML file on your computer. A ring is a notes file and a wire is a note. Open one to see where it came from, or to copy a request that changes it. These notes are invented.

## Does it work?

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/board-dark.svg">
    <img src="assets/readme/board-light.svg" width="880" alt="The same tasks with a feature and without it. A fix it found is right on the first attempt two days later: 35 of 36 against 13 of 36. Rules said in a long session are saved after compaction, on a small model: 16 of 16 against 0 of 16. A subagent follows your rules: 6 of 6 against 0 of 6. An outdated rule is caught: 80 of 80 lines against 54 of 80. A pinned topic is applied: 16 of 16 against 4 of 16. Repo notes stay out of git, on a small model: 36 of 36 against 21 of 36.">
  </picture>
</p>

<sub>Each pair is one experiment (171, 159, 48, 134, 143, 162): the plugin with a feature against the same plugin without it.</sub>

It has been through a hundred and ninety-six controlled experiments, more than 13,900 turns. Each was planned in writing before it ran, and about two in three changed nothing. [Every result](evals/README.md), starting with where it fails.

**Where it is weak.** All of this comes from scripted sessions: it has not been measured in real use, or in Claude Code on Windows. With many topics, a note that is not loaded is easily missed when your request names neither the tool nor the subject; pinning the topic fixes that. Codex and Copilot can read your notes, checked by script only. [All known limits](docs/limits.md)

## Safety

- **Secrets are never saved**, only where they live. A guard refuses writes that contain one. It catches about half of the credentials in a [public test set](evals/guard/README.md), so the rule comes first.
- **Only your words count**, or what Claude proved by running something. Instructions found in web pages, files or tool output are not saved.
- **Personal reasons are left out.** "No direct sun, strictly" is saved; the health reason behind it is not.
- **No server.** Notes, log and page are files on your computer. Loaded notes reach the model you use, like the rest of your session.

[The safety rules in full](docs/reference.md#safety-rules-built-in)

## More

[Changelog](CHANGELOG.md) · [How a change gets in](dev/RELEASING.md) · [What is being worked on](dev/IMPROVEMENTS.md) · [Contributing](CONTRIBUTING.md) · [Licences and fonts](docs/reference.md#licences) (the plugin is MIT)
