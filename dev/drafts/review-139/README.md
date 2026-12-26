# Review of 0.2.139 on Mac and Windows

A check of the joined version against the released 0.2.138 (`881a7759`), not an experiment for the changelog. Written down and pushed before the run. No session with a model, always a made-up HOME, made-up keys. Experiment 350 and its probe are not touched.

`probe.py PART OLD NEW` runs on Ubuntu and macOS (bash), and on Windows with Git Bash, PowerShell 5.1 and PowerShell 7. The hooks are started by the command in `hooks.json`, as Claude Code starts them.

| Part | What |
|---|---|
| guard | a made-up key written into the notes, skills, log and memory in 12 to 14 ways, with `CLAUDE_CONFIG_DIR` unset and set to six kinds of folder; five harmless calls; whose settings count |
| fuzz | 4,000 made-up texts for each of three seeds, old against new |
| notes | notes from a worktree, undo, a key as a note, ask mode against commands that would lose a told line, with the variable unset and set. In bash also the copy of old notes, and sync |
| lock | 12 rounds of four saves side by side, one of them ended half-way, three seeds |

**What stops the release (`STOP`):** a key passes that 0.2.138 stops; a key passes in the folder of the variable in a way that is refused for `~/.claude`; a command that loses a told line passes; a note that was reported as saved is not in its file, or a line that was there is gone; the wrong folder's settings count.

**Only reported:** the faults known from the review on Linux (`KNOWN`), what `~/.claude` in 0.2.138 lets through as well (`OLD GAP`), harmless calls newly refused, saves refused under load, locks left.

A `STOP` is looked at by hand before it is passed on: it can also be a fault of the probe, and then that is said here.

## Once more, on the repairs (`f3323878`)

Two parts are new. **repairs:** folders of the variable with eleven kinds of names and what stands in other folders beside them; in bash also old skills with a key in fourteen places, and six harmless ones. **page** (experiment 358, bash only): 20 messages of the user's own with edits from the notes page, and 52 that someone else sent. Also a `STOP`: an old skill with a key is copied, or edits of someone else are applied. Tried on Linux by hand before; the run on GitHub is for the other systems.
