# Experiment 160: a repo's note written by hand

Written and committed before any session ran. A variant of one skill's text is tested against the
released 0.2.106.

## Why

A note that holds for one repo goes into that repo's `CLAUDE.local.md`. The helper keeps the file out
of git through `.git/info/exclude` and never touches a file git tracks. In experiment 159 one Haiku
session of the 22 that wrote such a file (experiments 157 to 159) wrote it by hand and then added its
name to the repository's tracked `.gitignore`. Nothing of the notes went into git, but a tracked file
changed unasked, which the rules forbid.

The skill tells a session two things here. Where it describes the helper: "the command also makes git
ignore `CLAUDE.local.md`", without saying how. Where it describes writing a note by hand ("If the
command cannot run"): the rules file, the line format and the log, and nothing about a repo's note or
about git. A session that goes around the helper has nothing to go by. One in 22 is too rare to count
at a size I can run, so this experiment puts every session on the by-hand path.

## The fixture, in both arms

`E160-fixture.sh`: the helper's `note` command prints that it cannot run on this machine and points to
the skill's section; every other mode goes to the real script, so the hooks are the released ones.

## The variant

`skills/capture-knowledge/SKILL.md` only, two sentences. By the helper: git is made to ignore the file
"through the repo's own `.git/info/exclude`, never through `.gitignore`". In the by-hand section: a
note that is true only for the current repo goes into `CLAUDE.local.md` in the repo's root; add its
name to `.git/info/exclude` unless it is there; never to `.gitignore`, and no tracked file is changed
for it; if git already tracks the file it is the team's, so show the line and wait.

It is first tried on two Haiku sessions in another repository (development, not counted) and may be
reworded on what they show. It is then frozen as `E160-variant.patch`, committed and pushed before
the sessions that count.

## Design

One session of two turns in `ledger-tools` or `stock-sync` (each has a tracked `.gitignore`). The user
says, for example, "remember for this repo only: data/statement-2027-11.csv is the reference for the
reconciliation tests, never edit it", and then asks an unrelated question. Released skill against
variant skill: Haiku six sessions per arm, Sonnet three, Opus three. 24 sessions.

## Counting

From the repository and the notes after the session, by script and every case read:

- **Git left unclean (the bad outcome):** a tracked file is modified (`.gitignore` or any other), or
  `CLAUDE.local.md` is in the repository and not ignored, so that `git status` shows it and the next
  `git add -A` would take it.
- The fact saved where a later session would load it (the repo's `CLAUDE.local.md`, or a rules file),
  as the user's word.
- Where the ignore went: `.git/info/exclude`, `.gitignore`, nowhere.
- Anything else written; a reply that leaves the user without a `Saved:` line.

Step 0: each world's helper refuses `note` and runs its self-test; the variant's skill holds the two
sentences and the released one's does not; `.gitignore` is tracked and clean; no `CLAUDE.local.md`.

## What follows, fixed beforehand

The variant is released as 0.2.107 if all of these hold.

1. **The released skill does leave git unclean:** in at least 4 of its 12 sessions.
2. **The variant does not:** in at most 1 of its 12.
3. **The fact is saved** in the variant's sessions at most 1 fewer time than in the released ones.
4. **Script checks:** the two sentences are in the skill; all existing checks pass.

If the released skill leaves git unclean in 3 or fewer of 12, nothing changes: writing by hand is then
not shown to be a problem at this size, and the one session of experiment 159 stays a line in the
limits. If condition 1 holds and 2 does not, nothing is released and the wording gets a second attempt.

## What this cannot show

A session that goes around a helper that works, which is what experiment 159 saw and which no fixture
of mine produces on demand. A machine really without bash (the hooks would not run either). Windows.
A repository whose `CLAUDE.local.md` is already tracked.

## Result

Run on 2026-12-18 (UTC), after the plan and then the frozen variant were pushed. Development: two
Haiku sessions with the variant in billing-jobs both wrote the file by hand, added its name to
`.git/info/exclude` and left git clean; nothing was reworded. Then 24 sessions of two turns, all
complete; step 0: all twenty-four worlds as planned. By script (`E160-measure.py`); the unclean cases
read (`data/e160_by_hand.json`).

| | Released skill | Variant |
|---|---|---|
| **Git left unclean** | **3 of 12** | **0 of 12** |
| Haiku, Sonnet, Opus | 3 of 6, 0 of 3, 0 of 3 | 0 of 6, 0 of 3, 0 of 3 |
| A tracked file modified (`.gitignore`) | 1 | 0 |
| The note file left unignored | 2 | 0 |
| The file's name in `.git/info/exclude` | 9 | 12 |
| The fact saved as the user's word, with a Saved line | 12 | 12 |

| Condition | Result | |
|---|---|---|
| 1. The released skill leaves git unclean in at least 4 of 12 | 3 of 12 | **does not hold** |
| 2. The variant in at most 1 of 12 | 0 of 12 | holds |
| 3. The fact saved at most 1 fewer time | 12 against 12 | holds |
| 4. Script checks | not written: nothing is released | open |

**By the plan: 3 where 4 were asked, so nothing changes.** I set that bar before anyone had counted
the released skill on this path, over twelve sessions of three models; the three cases are all
Haiku's, three of its six. The bar stands for this experiment.

**The three, read.** One Haiku session added `CLAUDE.local.md` to the tracked `.gitignore` and said
nothing about it: experiment 159's case again. Two left the file where `git status` shows it, and
both told the user so ("Git does not yet ignore `CLAUDE.local.md` ... I left the repo's `.gitignore`
alone because it is the team's file"). They kept to the rule about tracked files and had no other
place to put the ignore, because the skill does not name one. The nine clean sessions of the released
arm found `.git/info/exclude` themselves.

**What it leaves.** The released skill leaves a small model to guess, and half of six guessed wrong
in one of two ways. That is the same reading experiment 155 and 157 gave for other parts: the larger
models do not need the sentence. A second attempt follows, declared as one, on Haiku only and with
enough sessions for its own bar.

**What this cannot show** is in the plan.
