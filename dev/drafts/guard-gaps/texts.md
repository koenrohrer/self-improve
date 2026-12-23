# Texts for the release

Numbers in capitals come from the counted run.

## CHANGELOG.md

One line in the list: `- Security fix: four ways in which a key could get past the secret check are closed.`

### Security fix: four ways in which a key could get past the secret check are closed
- **What was wrong.** The check that keeps passwords and keys out of your notes could miss one in four cases:
  - The key was made only of the digits 0 to 9 and the letters a to f, and was joined to a word (`staging-gateway-` and then the key).
  - A sign that nobody sees stood in front of the key. Such signs come along when you copy from a web page or a chat.
  - A command first went into the folder `.claude` and then wrote to a note by its short name.
  - The key was already saved behind a long dash or an arrow. New notes were stopped there, but the search through saved notes did not find it.
- **Now** all four are caught, also on Windows without Git Bash (there the search through saved notes does not exist).
- **What you can do.** Run `/self-improve:doctor` once: it looks through what is already saved and names file and line, never the value.
- **What it costs.** Nothing you would notice: a call takes as long as before. A command that uses a key and runs in the folder `~/.claude` itself is now stopped when it names the `rules` or `skills` folder, even if it writes nothing there.
- **The evidence.** Experiment NNN on Windows Server 2025, Ubuntu 26.04, macOS 15 and the owner's Mac, three seeds each. Hex keys joined to a word: HEX_R of 100 stopped before, now HEX_V. Unseen signs: UN_R of 56, now UN_V. Folder first: CD_R of 64, now CD_V. Saved behind a dash or an arrow: SCAN_R of 60 found, now SCAN_V. No harmless text more was refused. On public code (CredData, both halves) nothing changed: HELD and TUNE.
- **Not covered.** A hex key of 12 to 15 digits joined to a word still passes, because the short hash in the name of an image looks the same. A password with signs such as `!` or `#` in it can pass when it is called something other than a password, such as "api key".

## docs/limits.md

1. Line "VS Code's Copilot on Windows". Old:
   `A command is checked for secrets when it names the notes folder; one that first goes into that folder and then writes by a short name is not.`
   New:
   `A command is checked for secrets when it names the notes folder, since 0.2.N also when it first goes into that folder and then writes by a short name.`

2. Line "A secret written into a note". Old:
   `One made only of 0 to 9 and a to f still passes, like the hash in the name of an image.)`
   New:
   `One made only of 0 to 9 and a to f passed until 0.2.R; since 0.2.N it is stopped from 16 digits on: HEX_V of 100, HEX_R before, experiment NNN. With 12 to 15 digits it still passes, like the short hash in the name of an image.) (Since 0.2.N a sign that nobody sees, such as a zero-width space, no longer hides a key.)`

3. The same line. Old:
   `punctuation inside a key that is not called a password,`
   New:
   `punctuation inside a key that is not called a password (76 to 78 of 80 made-up ones pass; a rule for it caught 6 more of 15,285 real credentials and refused 2 more harmless lines, so it was left out in 0.2.N),`

4. The line that begins "For a shell command the guard reads the text and does not run it". Old:
   `a folder name that is itself split across variables, or a script that writes the file, still gets past.`
   New:
   `since 0.2.N also a command that first goes into the folder or runs in it. A folder name that is itself split across variables, or a script that writes the file, still gets past. So does, in Claude Code on Windows, a PowerShell command that runs in the folder and never names it. A command with a key in it that runs in ~/.claude and names its rules folder is refused even when it writes nothing there.`

5. Line "Windows without Git Bash", at its end:
   ` The secret guard there is stricter in one case: a name with a hash of 12 to 15 digits behind a word like "token" can be refused.`

## docs/reference.md, README.md

No change.

## dev/IMPROVEMENTS.md, "How well it works"

`| NN | Four ways past the secret check | hex keys joined to a word, signs nobody sees, a command that goes into the folder first, --scan behind a long dash; known since experiments 207 to 239 | 95 of 100 made-up ones of each kind stopped, no harmless text more refused, no slower call | **done** in 0.2.N (experiment NNN). Open: hex keys of 12 to 15 digits; passwords with signs behind another name than "password" (a rule caught 6 more of 15,285 credentials on CredData and refused 2 more of 45,713 harmless lines) |`

## dev/HANDOFF.md

The line "**Open faults:** a zero-width space in a note becomes a plain space on a Mac." goes: the notes page has kept it since 0.2.132, the check of a note (`--found`) since 0.2.N.
