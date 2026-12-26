# The first repo note with a moved settings folder, in the real Claude Code

Written on 2026-12-26, before the run. It is no experiment with a number: it checks the small repair `b5ffb5b6` with its narrower form `c63548a9`, which was made on the join of 0.2.139 and has no count of its own.

**What was wrong.** With `CLAUDE_CONFIG_DIR` set Claude Code does not load `~/.claude/CLAUDE.md`, and passes over it when it decides about a repo's `AGENTS.md`. Since 345 the plugin took that file for one of the team's when the repo lies in the home folder. So the first repo note got no line `@AGENTS.md`, and the team's rules were no longer loaded. The first form of the repair reached too far: where the home folder or `~/.claude` is the repo itself, or the repo's file is a link to that one, `~/.claude/CLAUDE.md` is one of the repo's files, Claude Code loads it, and `AGENTS.md` came in addition from the first note on. Now the file is passed over only in a folder above the repo. The script checks can hold what the plugin writes, not what Claude Code loads.

## The run

`probe.py`, once, by `first-note.yml` (this folder; it lies in `.github/workflows/` for that push alone) on `koen/project-thread-gzlx75`: Linux, macOS, and Windows with Git Bash, PowerShell 5.1 and 7, each with the variable set and unset, seed 35701. Claude Code 2.1.358 with a stand-in for the model's server; no account, no model, everything made up.

- **o** is the released 0.2.138 (`881a7759`), **v** the join, **w** the join without the repair (`500d8262`).
- **A note from a worktree** in 25 kinds of repo: the 20 of 344, front matter in three places (354), a `CLAUDE.md` in `~/.claude` and one in the folder the variable names. Sessions start in the worktree, the main folder, a new worktree and a subfolder.
- **A first note in the main folder** in the same 25, and beside the 69 forms of a `CLAUDE.md` of 354, 40 of them drawn with the seed.
- **The home folder or `~/.claude` is the repo itself:** a first note in the main folder and in a worktree inside it.

## What has to hold, in every system, shell and setting

1. After a note from a worktree, no rule and no note is missing in any of those places that 0.2.138 keeps. A note that outlives the worktree with 0.2.138 still does.
2. The same after a first note in the main folder.
3. A session in the main folder is given all it was given before that first note, and the note. Three kinds are left out, and only where 0.2.138 loses the rule as well: an `AGENTS.md` above the repo, which the reply names, and a `CLAUDE.local.md` that is there already with only a comment or only front matter in it.
4. Every note is saved, and one from a worktree is loaded there.
5. A `CLAUDE.md` counts as none exactly where it does for Claude Code, and the reply says so there.
6. Ask mode and the secret guard watch the notes file in both places; reading it is free.
7. With the variable unset, v does the same as w: the same files, replies and loaded texts.
8. With the variable unset, v writes the same bytes as 0.2.138 at a first note in the main folder, wherever 0.2.138 loses nothing.
9. The test sees the faults, or the run counts for nothing: o loses the `AGENTS.md` in the first 14 forms, and w beside a `CLAUDE.md` in `~/.claude`, exactly when the variable is set.
10. Where the home folder or `~/.claude` is the repo itself, a session after the first note is given the same rules as before, no less and no more, and the note.

It is judged once. A job that GitHub ends for a reason of its own is run again with the same seed. If a rule does not hold, nothing is changed before the coordinator of the project knows.

## Seen before the run

On Linux, seeds 901 and 902, set and unset: all held, but rule 3 at first had only the `AGENTS.md` above the repo left out, and failed on the two kinds of `CLAUDE.local.md`. 0.2.138 loses the rule there too, so it is an older gap and none of this repair's. The rule was changed before the run, and the gap is named in `docs/limits.md`.

The first form of the repair held rules 1 to 9 on all systems in a trial with seed 903 (run 51928161612, 10 of 10 jobs). With the narrower form all ten held on Linux (seed 904). The release thread's own look, 10 layouts with 6 settings of the variable, some with links, run again on Linux with the narrower form in 2.1.358: it differs from the join without the repair in two of 60 cases, the two that were wrong, and loses nothing.

With seed 905 all ten rules held on all systems (run 51930122433, 13 of 13 jobs, with the script checks of the folder on Windows). One of those script checks asked nothing by a fault of mine: the one for a home folder in its short form. Put right, it showed a gap in PowerShell 5.1 and 7, which 0.2.138 has as well, with the variable set and unset (run 51931672940): the short form is not known again as the same folder. It is named in `docs/limits.md` and not repaired here. In Git Bash it holds, and capitals hold everywhere.

## Result: passed (2026-12-26, commit 0279f35e, run 51932348286, once)

All rules held in all ten jobs, 90 of 90 (rules 7 and 8 are asked with the variable unset alone). No job was run again. Every rule's line is in `first-note-count.txt`.

- Of 94 repos in which a first note was taught in the main folder, 0.2.138 lost a rule in 29, the join in 3, on every system and in every shell. The three are the known gaps of rule 3.
- Without the repair the join lost one more, beside a `CLAUDE.md` in `~/.claude`, and only with the variable set.
- With the variable unset the repair changed nothing.

**Not tested:** an interactive session, and Claude Code 2.1.300 by this probe. The release thread looked at that version on Linux and macOS, with the first form of the repair and with the narrower one: there `~/.claude/CLAUDE.md` is still loaded with the variable set, so `AGENTS.md` comes in addition from the first note on. The layouts with links were looked at on Linux and macOS only.
