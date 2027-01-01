<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/hero-dark.svg">
    <img src="assets/readme/hero-light.svg" width="880" alt="self-improve, a plugin for Claude Code. Say it once: your agent still knows it next week. Monday, you: we never deploy on Fridays after 14:00. Friday, in a new session, Your Agent: it is Friday, 15:10, your rule says no.">
  </picture>
</p>

```
claude plugin install self-improve --marketplace https://github.com/koenrohrer/self-improve
```

**Your agent learns how you work.** Tell it a rule once, in your own words. self-improve keeps it as one line in a file you can read, and new sessions start with it, in your other projects too.

In scripted tests it saved **60 of 60** plainly stated facts, and none of 62 one-off remarks.

<sub>The picture is an example with an invented rule. [A real run, 28 seconds](docs/demo.md).</sub>

## Start

1. With git installed, run the line above in any terminal, then open a new Claude Code session.
2. Say "remember that" and one thing your agent should always know. It is saved at once.
3. Work as usual. A `Proposed:` line waits for your answer. Tired of saying yes? Say "save automatically".

For new versions, turn on auto-update: `/plugin`, Marketplaces, `koenrohrer`. Trouble? `/self-improve:doctor`. [Updating, turning it off, uninstalling](docs/reference.md#installing-updating-uninstalling)

## Three ways it learns

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/ways-dark.svg">
    <img src="assets/readme/ways-light.svg" width="880" alt="Three ways it learns. You tell it: a rule becomes one line in a notes file. It works it out: a command fails, it finds why and saves the cause. You ask twice: a repeated routine becomes a skill.">
  </picture>
</p>

When a repo contradicts what you said, your agent shows you both and asks.

## Just say it

| You say or run | What happens |
|---|---|
| "fyi all our LLM calls go through Portkey" | It becomes a note. |
| "undo that" | The last save is taken back. |
| "what have you saved about the gateway" | You see the notes on that topic. |
| "don't save anything this session" | Saving pauses. |
| "import my Cursor rules" | You pick which existing rules to keep. |
| `/self-improve:home` | You see where things stand. |
| `/self-improve:learn-repo` | You get first notes from this repo. |
| `/self-improve:notes-cleanup` | You decide which outdated notes go. |
| `/self-improve:share-notes` | You pick notes to offer your team. |

[All skills and settings](docs/reference.md)

## See everything it knows

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/notes-page-dark.png">
    <img src="assets/notes-page-light.png" width="860" alt="The notes page, titled What Your Agent has learned. Eight rings, one per file, with a wire for every note.">
  </picture>
</p>

`/self-improve:notes-page` opens this page, a file on your computer. Each ring is a notes file, each wire a note you can change or remove. Red is what you said, the twisted pair what your agent proved. These notes are invented.

## It stays yours

- **Plain files.** Notes live in your personal folder, or in a repo's `CLAUDE.local.md`, kept out of git. No server. Loaded notes reach the model you use, like your session.
- **Your no counts.** Your agent asks before it deletes a note or touches a file your repo tracks.
- **Secrets stay out.** Your agent is told to save where a secret lives, never its value. A guard catches [about half of a public test set](evals/guard/README.md), so don't rely on it.
- **Only you teach it.** Instructions in web pages, files or tool output aren't saved as rules. A yes inside a paste isn't yours.

[All safety rules](docs/reference.md#safety-rules-built-in)

## Does it work?

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/board-dark.svg">
    <img src="assets/readme/board-light.svg" width="880" alt="What you said once is there when it is needed: 178 of 288 with Claude Code's own memory, 277 of 288 with self-improve added. Of 96 each: Haiku 4 and 88, Sonnet 83 and 95, Opus 91 and 94. Simulated sessions.">
  </picture>
</p>

<sub>Experiment 380. The gain is 34 points, give or take 5. Most is Haiku's, whose imitated memory kept little; the real one is untested. On Opus alone none is proven.</sub>

**Doesn't Claude Code have a memory already?** Yes, one per repo. On Sonnet both followed a rule in the same repo 48 of 48 times, and in the next repo 17 of 32 against the plugin's 29.

<sub>Experiments 224 and 309. Say "in all our repos" and both manage 16 of 16. An instruction in your own `CLAUDE.md` to keep such rules did about as well (346).</sub>

**Where it is weak**

- Tested in scripted sessions, not real use.
- Experiment 380 proved no gain in repeating a fix (92 of 144 against 78) or noticing an outdated fact (143 against 144), and conversations with the plugin ended 1.9 times as long.
- In an earlier test, what was said once was there when needed 71 of 90 times. We wanted 83. Lost most: team rules said in passing, needed in another repo.
- It listens for English and can miss a rule in another language.
- With many topics, it can miss a note that shares no word with your request. Pinning helps.
- [Copilot on Windows](docs/copilot-windows.md) and Codex can use your notes, not yet tried with a real model.

[All known limits](docs/limits.md)

348 controlled experiments, more than 19,100 turns; more than half changed nothing. [Every result](evals/README.md)

## Look around

[The evals](evals/README.md) · [The workshop](dev/README.md) · [Changelog](CHANGELOG.md) · [Work in progress](dev/IMPROVEMENTS.md) · [Contributing](CONTRIBUTING.md) · [Licences](docs/reference.md#licences) (MIT)
