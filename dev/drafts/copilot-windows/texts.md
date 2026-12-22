# Texts for the release, NNN = the experiment's number, 0.2.N = the version

The old lines are those of `side/next-base` (55798c4). If the entry of 212 (saving from other apps, 211 before the numbers moved) has changed one of them by then, keep its words and add the new sentence.
**Order: the Windows port (`side/windows-3`) first, or in the same release.** This part calls its scripts and does nothing without them.

## CHANGELOG.md

```
## 0.2.N
Your notes now work in VS Code's Copilot on Windows, without Claude Code and without Git Bash.

- **What you get.** Install the plugin in VS Code and each new Copilot chat starts with your standing rules, your notes and the notes of the repo you are in. A fact you tell it there is saved the same way as in Claude Code, with the same log and the same undo. A password or key on its way into the notes folder is refused. [The guide](docs/copilot-windows.md) is written for people who do not program.
- **If you had installed it in Copilot on Windows before: update.** Up to 0.2.125 it blocked every file change and every command there (8 of 8 in a test). Its checks were written for another shell, and Copilot refuses a call when such a check fails.
- **The evidence.** Experiment NNN, in VS Code itself on Windows Server 2025, with a stand-in for the AI, three seeds, with PowerShell 7 and with the 5.1 that comes with Windows. The notes, the rules and the way to save were there once each in 6 of 6 runs. All 72 facts with odd signs came back as they were told. Of 18 tries to write a made-up key into the notes none got through, and none of 36 ordinary calls was blocked. The check takes 0.2 to 0.6 seconds for each edit or command.
- **What stays out.** Notes under "about me" are not given to Copilot. Your other notes go to the company behind the model you use there, as the rest of the chat does.
- **When scripts are not allowed to run** on your computer, the chat says so in one line and nothing is blocked. When your company switches plugins or hooks off, nothing of the plugin runs, so it cannot say anything: the guide shows where to look and what to ask your IT department.
- **Not covered.** A real Copilot subscription: whether the AI there saves at the right moments is not known. On a Mac and on Linux the plugin does nothing when it is installed in Copilot; there, "use my notes in Copilot" is still the way. The weekly digest, the look back and the notes page need Claude Code.
```

## docs/limits.md, line 50

Old: `**Claude Code first; Codex and Copilot can only read.** The plugin is built and tested for Claude Code.`
New: `**Claude Code first.** The plugin is built and tested for Claude Code.`

Old, the last words of the line: `not on Windows. The rest of the plugin's hooks are for Claude Code only: do not install the plugin itself in another app.`
New: `not on Windows. Do not install the plugin itself in another app, with one exception: VS Code's Copilot on Windows, see the next line.`

New line below it:
```
- **VS Code's Copilot on Windows (since 0.2.N).** Installed in VS Code, the plugin gives new Copilot chats your notes, saves from there and keeps secrets out of the notes, without Claude Code or Git Bash ([guide](copilot-windows.md)). Run in VS Code 1.151.1 on Windows Server 2025 with a stand-in for the AI (experiment NNN); not with a real model, and not on a company's laptop. The reminder that comes with every message in Claude Code does not exist there. At most 20,000 characters of notes are handed over, what you told first, and the chat is told how many are left out. Notes under "about me" stay out. In a git repo on a computer without git, the repo's own notes stay out too, because nobody can tell whether git tracks the file. Up to 0.2.125 the plugin blocked every edit and command in Copilot on Windows. On a Mac and on Linux it does nothing in Copilot.
```

## docs/reference.md

Line 125, add at the end: ` In VS Code's Copilot on Windows you install the plugin itself, since 0.2.N: [the guide](copilot-windows.md).`

Line 143, add before `Not run in those apps yet`: `Not needed in VS Code's Copilot on Windows when the plugin is installed there. `

## README.md, line 77 (895 words before and after)

Old: `Codex and Copilot can read your notes, checked by script only.`
New: `Codex and [Copilot on Windows](docs/copilot-windows.md) were checked without a real model.`

## dev/IMPROVEMENTS.md, row 1, last column

`Copilot on Windows: built and run in VS Code with a stand-in for the model (experiment NNN), 0.2.N. Open: once by hand with a subscription, on the owner's laptop (the 2-minute check in docs/copilot-windows.md); Codex once by hand`

## dev/portability/COMPATIBILITY.md, a new row under "Built-in Copilot in VS Code 1.151.1"

`| The plugin installed in VS Code 1.151.1 Copilot on Windows | VERIFIED NATIVE | Start, save, undo, guard, resume, with PowerShell 7 and 5.1, no Git Bash, no Claude Code; stand-in model ([test](../test_copilot_app.cjs), experiment NNN) |`

## For the release steps

- `dev/release.py` now also raises the version in `plugin/plugin.json`, and `dev/test_docs.py` fails if the two manifests differ.
- `checks.yml` has a new job `copilot-windows` in four parts. It downloads VS Code's newest version each time, so a change on their side can turn it red without a change on ours.
