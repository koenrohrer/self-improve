# Texts for the release, NNN = the experiment's number, 0.2.N = the version

The old lines are those of `side/base-132` (387283bd).

## CHANGELOG.md

One line for the list at the top of the version:

```
- Your notes work in VS Code's Copilot on Windows, without Claude Code and without Git Bash.
```

The section:

```
### Your notes in VS Code's Copilot on Windows
- **What was wrong.** Installed in Copilot on Windows, the plugin did nothing useful, and up to 0.2.125 it blocked every file change and every command there (8 of 8 in a test). If you installed it there, update.
- **Now** each new Copilot chat starts with your standing rules, your notes and the notes of the repo you are in. A fact you tell it there is saved as in Claude Code, with the same log and the same undo. A password or key on its way into the notes folder is refused.
- **What you can do.** Install the plugin in VS Code. [The guide](docs/copilot-windows.md) is written for people who do not program.
- **The evidence.** Experiment NNN, in VS Code itself on Windows Server 2025, with a stand-in for the AI, three seeds, with PowerShell 7 and with the 5.1 that comes with Windows. The rules, the notes and the way to save were there once each in 6 of 6 runs with this version, in 0 of 6 with the one before. All 72 facts came back as they were told. Of 42 tries to write a made-up key into the notes, by file or by command, none got through; before, 12 did. None of 36 ordinary calls was blocked. The check takes 0.3 to 0.6 seconds for each edit or command.
- **What stays out.** Notes under "about me" are not given to Copilot. Your other notes go to the company behind the model you use there, as the rest of the chat does.
- **When something is switched off.** When Windows does not let scripts run, the chat says so in one line and nothing is blocked. When your company switches plugins or hooks off, nothing of the plugin runs, so it cannot say anything: the guide shows where to look and what to ask your IT department.
- **Not covered.** A real Copilot subscription: whether the AI there saves at the right moments is not known. On a Mac and on Linux the plugin does nothing when it is installed in Copilot; there, "use my notes in Copilot" is still the way. The weekly digest, the look back and the notes page need Claude Code.
```

## docs/limits.md, line 50

Old: `**Claude Code first; Codex and Copilot are untested there.** The plugin is built and tested for Claude Code.`
New: `**Claude Code first; Codex and Copilot are untested with a real model.** The plugin is built and tested for Claude Code.`

Old, the last words of the line: `The rest of the plugin's hooks are for Claude Code only: do not install the plugin itself in another app.`
New: `Do not install the plugin itself in another app, with one exception: VS Code's Copilot on Windows, see the next line.`

New line below it:
```
- **VS Code's Copilot on Windows (since 0.2.N).** Installed in VS Code, the plugin gives new Copilot chats your notes, saves from there and keeps secrets out of the notes, without Claude Code or Git Bash ([guide](copilot-windows.md)). Run in VS Code 1.151.1 on Windows Server 2025 with a stand-in for the AI (experiment NNN); not with a real model, and not on a company's laptop. The reminder that comes with every message in Claude Code does not exist there. At most 20,000 characters of notes are handed over, what you told first, and the chat is told how many are left out. Notes under "about me" stay out. In a git repo on a computer without git, the repo's own notes stay out too, because nobody can tell whether git tracks the file. A command is checked for secrets when it names the notes folder; one that first goes into that folder and then writes by a short name is not. Up to 0.2.125 the plugin blocked every edit and command in Copilot on Windows. On a Mac and on Linux it does nothing in Copilot.
```

## docs/limits.md, line 72

Old: `switching a repo off by command, and notes for Codex and Copilot.`
New: `switching a repo off by command, and notes for Codex (for Copilot see the line on VS Code above).`

## docs/reference.md

Line 126, add at the end: ` In VS Code's Copilot on Windows you install the plugin itself, since 0.2.N: [the guide](copilot-windows.md).`

Line 145, add before `Not run in those apps yet`: `Not needed in VS Code's Copilot on Windows when the plugin is installed there. `

## README.md, line 78 (899 words before, 898 after)

Old: `Codex and Copilot can read your notes and add to them, checked by script only.`
New: `Codex and Copilot ([Windows](docs/copilot-windows.md)) share your notes, not yet tried with a real model.`

## dev/IMPROVEMENTS.md

Row 1, last column: `working: the script part is done in 0.2.127 (experiment 214); Copilot on Windows is built and run in VS Code with a stand-in for the model, 0.2.N (experiment NNN). Open: once by hand with a subscription, on the owner's laptop (the 2-minute check in docs/copilot-windows.md); Codex once its limit is back`

## dev/portability/COMPATIBILITY.md, a new row under "Built-in Copilot in VS Code 1.151.1"

`| The plugin installed in VS Code 1.151.1 Copilot on Windows | VERIFIED NATIVE | Start, save, undo, guard, resume, with PowerShell 7 and 5.1, no Git Bash, no Claude Code; stand-in model ([test](../test_copilot_app.cjs), experiment NNN) |`

## For the release steps

- **`plugin/plugin.json` carries the version too.** It says 0.2.131 here. `dev/release.py` raises it with the others, and `dev/test_docs.py` fails if the two manifests differ: if the version was raised before `plugin.patch` goes in, set it by hand.
- `checks.yml` has a new job `copilot-windows` in four parts. It downloads VS Code's newest version each time, so a change on their side can turn it red without a change on ours.
