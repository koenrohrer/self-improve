# Experiment 353: the first repo note, taught in a worktree. Dropped on 2026-12-26, not counted

344 keeps the first note of a repo in the worktree where it was taught, and the reply says that it goes with it. This was to put it into the main folder when a `CLAUDE.md` with text lies there and in the worktree. The change is `variant.patch`, with its script checks in
`checks.patch`, on top of the two patches of 344 in `evals/analysis/experiments/300-399/E332-set/`.

## Why it was dropped

**It takes the team's rules from another worktree.** A repo has a `CLAUDE.md` and an `AGENTS.md`, and a second worktree inside it is on a branch with the `AGENTS.md` alone. After a first note taught in the first worktree, a session in the second one still has its
`AGENTS.md` with 0.2.138 and with 344, but not with this change. The release thread saw it in the real Claude Code 2.1.300, one look per case. The plan had named the harm and called it the one of today, which is true only of a note taught in the main folder (row 109).

A look at all worktrees would close a part of it, but not a worktree made later from such a branch. That a note goes with its worktree is said when it is saved; that rules are missing is said by nobody. So the first is the smaller harm, and it stays a limit.

## What was seen, all without a count

- Run 51911542263, commit 50ffe937: `probe.py`, seed 35396, passed on Windows, macOS and Ubuntu, and so did the script checks that ran beside it. The probe has no repo of the kind above, so its passing says nothing about it.
- **Which `CLAUDE.md` counts, in 24 forms,** in the real Claude Code 2.1.358 on the three systems (`FORMS` in `probe.py`). Front matter goes from a first line `---` to the next line `---`, blanks aside, also when it is no YAML. A file with nothing but that counts as none;
  without an end it is text. 0.2.138 with 344 takes such a file for one with text, wrongly in 12 of the 24 forms, on Linux. The part of `variant.patch` in `has_text` and `Has-Text` puts all 24 right and does not need the rest (row 103).
