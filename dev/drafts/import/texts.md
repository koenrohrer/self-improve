# Texts for the release (item 8), wording to adapt

Written against `side/next-base` (55798c4). NNN is the experiment, 0.2.R the version before, 0.2.N the new one, X, Y, Z numbers of the counted run. Line numbers are those of that commit.

## CHANGELOG.md, new entry

## 0.2.N
You can bring in the rules you already have. Say "import my Cursor rules" or "bring in my CLAUDE.md".

- **What was.** If you had rules written down already, for Claude Code, Codex, Copilot or Cursor, nothing brought them into your notes. You had to say them again.
- **Now** you get them as a numbered list, each with its file and line and a remark if it is saved already. You say which numbers to keep, and whether they hold for this repo or everywhere. Nothing is saved before you answer, in auto mode too. Your files are only read, never changed.
- **Which files.** In the repo `CLAUDE.md`, `AGENTS.md`, the Copilot instructions in `.github`, `.cursor/rules` and `.cursorrules`; in your home folder the `CLAUDE.md` of Claude Code and the instructions of Codex and Copilot. What Claude Code loads by itself is marked, so that you do not save it twice.
- **Secrets stay out.** A line that looks like a password or key is named by file and line only. The guard behind this does not know every wording, so look at the list before you say yes.
- **The evidence.** Experiment NNN on Windows Server 2025, Ubuntu 26.04, macOS 15 and the owner's Mac, 60 made-up repos on each: of X lines none was lost or listed twice, all Y chosen lines were saved word for word, and none of Z planted secrets was shown or saved.
- **Not covered.** Code, tables and texts over 800 bytes are named in the list but cannot be picked. `AGENTS.md` in subfolders or in `.claude`, and rules kept in Cursor's settings, are not looked at. Whether Claude always shows the whole list and waits was not tested, and Codex, Copilot and Cursor were not run.
- Script checks: (the usual line), and 228 for the import (223 on Windows, where links are not tried).

## docs/limits.md, a new line behind line 92 (the one that begins "- Learning a repo (`/self-improve:learn-repo`) was tested on one small made-up service repo"); no old line changes

- Bringing in rules that are already written down (since 0.2.N, experiment NNN) was tested by script, on 60 made-up repos and four systems: none of X lines lost or listed twice, none of Z planted secrets shown or saved. Whether a session uses the command, shows the whole list and waits for your answer was not tested; the script saves nothing without the number of the list and an OK, but both come from the session. Code, tables and texts over 800 bytes are named by line and cannot be picked. A secret in a wording the guard does not know is listed like any other line. Links in a repo are not followed. Not looked at: `AGENTS.md` in subfolders or in `.claude`, Cursor's user and team rules (they are in its settings), and the profile folder of VS Code. File names and formats are from the public documentation; Codex, Copilot and Cursor were not run.

## docs/reference.md

Line 46, old:

| learn-repo | Reads the current repo and writes the first notes for the tools you name. Each note is the convention with a placeholder, and this repo's own value after "here:", so that it can be followed in another repo. |

new:

| learn-repo | Reads the current repo and writes the first notes for the tools you name. Each note is the convention with a placeholder, and this repo's own value after "here:", so that it can be followed in another repo. Since 0.2.N it also brings in rules you already have: it lists what the repo's `CLAUDE.md`, `.claude/CLAUDE.md`, `AGENTS.md`, `.github/copilot-instructions.md`, `.github/instructions/**/*.instructions.md`, `.cursor/rules/**/*.mdc` and `.cursorrules` say, and in the home folder `~/.claude/CLAUDE.md`, `~/.codex/AGENTS.md`, `~/.copilot/copilot-instructions.md` and `~/.copilot/instructions/**/*.instructions.md`. You pick the numbers and the place; nothing is saved before that, in auto mode too, and the files are only read. |

Line 91, old:

| `/self-improve:learn-repo portkey n8n` | First notes for the tools you name, read from the current repo. |

new, two lines:

| `/self-improve:learn-repo portkey n8n` | First notes for the tools you name, read from the current repo. |
| "import my Cursor rules", "bring in my CLAUDE.md" | Since 0.2.N: what your rule files say, as a numbered list; you pick what to keep. "Undo that" takes back one file's lines at a time. Not yet tested in sessions; if Claude does not find it, run `/self-improve:learn-repo import my rules`. |

## README.md: 895 words before, 898 after (count again if another release changed it: the check wants fewer than 900)

Old:

| `/self-improve:learn-repo portkey n8n` | First notes for those tools, from this repo. |

new:

| `/self-improve:learn-repo portkey n8n` | First notes on those tools; or say "import my Cursor rules". |

## dev/IMPROVEMENTS.md

Row 8, old:

| 8 | Bring in what is already there | nothing | `CLAUDE.md`, Copilot instructions and Cursor rules are read, shown as a list and saved after a yes; 0 lines lost or doubled on 20 sample repos; secrets are left out | open |

new:

| 8 | Bring in what is already there | nothing | `CLAUDE.md`, Copilot instructions and Cursor rules are read, shown as a list and saved after a yes; 0 lines lost or doubled on 20 sample repos; secrets are left out | **done** in 0.2.N (experiment NNN): 0 of X lines on 60 repos and four systems, 0 of Z secrets, `AGENTS.md` and the home folder too. That a session shows the list and waits is told to it, not measured |

A new row for the first table, "What it can do" (36 is the next free number on that commit). A proposal only, nothing is built:

| 36 | The first note for a repo does not switch off its `AGENTS.md` | Claude Code (2.1.277 and later) loads a repo's `AGENTS.md` by itself only while there is no `CLAUDE.md`, `.claude/CLAUDE.md` or `CLAUDE.local.md` in the folder or above it. The first note for "this repo" makes a `CLAUDE.local.md`, and the save says nothing; only the import warns. From the documentation, read twice on 2026-12-21, not tried; found while building item 8 | in 20 made-up repos where the save would switch the file off, it stays loaded or the reply says so, 20 of 20; in 20 others (a `CLAUDE.md` there or above, no `AGENTS.md`, the setting that loads both or none) nothing is added, 0 of 20; seen once in a real session with `/context all` | open |

What the documentation (code.claude.com/docs/en/memory) says for that row: `~/.claude/CLAUDE.md`, a managed `CLAUDE.md` and `.claude/rules/` do not count, so notes under a topic switch nothing off. The setting "Project instructions" (`instructionFiles` under `pluginConfigs`, only in the user's or managed settings) has a value that loads both files;
the page itself suggests it to people who keep a `CLAUDE.local.md`. A line `@AGENTS.md` is described for `CLAUDE.md`. For `CLAUDE.local.md` the page does not show it, but says the file "is treated the same way". So it should work there and has to be tried first; the import offers it with those words.

## dev/COVERAGE.md

learn-repo has a second way in, checked by script only.
