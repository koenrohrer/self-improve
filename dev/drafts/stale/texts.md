# Texts for the release (item 4), wording to adapt

For the version that also holds item 3 (experiment 234), on which this builds. NNN is the experiment, 0.2.N the version; A to D are numbers of the counted run. **If the sessions miss their line, none of this is released.**

## CHANGELOG.md, a part of the version's entry

In the list at the top:

- The notes check finds what is out of date, and asks before it removes anything, in auto mode too.

### The notes check finds what is out of date, and asks before it removes anything

- **What was.** In auto mode the check removed some notes by itself: ones Claude had worked out and whose check failed, that had no check, or that were about another repo and older than three months. That was how experiments 75 and 76 had set it up. Two notes of yours that contradict each other could both stay.
- **Now nothing goes without your yes.** Say "check my notes" and you get a numbered list, each line with its reason: it ran out, it names a file or command the repo no longer has, a newer note says otherwise, or nobody has needed it for half a year. You answer with the numbers that should go. "Undo that" brings one back.
- **What this changes for you.** The check asks more than before. A note about another repo, which cannot be checked from where you are, now stays, however old it is, until nobody has needed it for months.
- **The evidence.** Experiment NNN, sessions with Haiku, Sonnet and Opus on made-up notes, 20 of them out of date and 40 good: on Sonnet and Opus A of 12 sessions listed at least 18 of the 20 and at most one good one; on Haiku B of 6. In C of 18 sessions nothing was removed before the answer, and after it only the three that were named.
- **Not covered.** Real notes: the sets were made up by a model. "No longer there" needs the repo's git history of the last two years. At most 30 older notes are shown beside newer ones, so in a very large collection a contradiction can go unseen. If another check has changed a note's month since, "undo that" says so and leaves it. In ask mode, "remove the first three, keep the others" makes Claude ask again, because it holds a "keep"; "1, 2 and 3" does not. On Windows without Git Bash there is no list.
- Script checks: CHECKS for the list.

## docs/limits.md

A new line behind the one on the track record:

- The list of notes that may be out of date (since 0.2.N, experiment NNN) is meant to miss one rather than doubt a good one. By script it named or paired D of 20 planted notes on each of two sets whose notes its author had not read, and no more than one of 40 good ones. Whether two notes contradict each other is judged by the session: at least 18 of 20 found and at most one good note listed in A of 12 sessions on Sonnet and Opus, B of 6 on Haiku. The sets are made up and hold more outdated notes than a real folder. "No longer there" needs the repo at hand and its git history of the last two years. At most 30 older notes are shown beside newer ones.

In the line that begins "- The notes check (`/self-improve:notes-cleanup`) was tested on thirteen seeded notes", old:

and logged the text of what it removed, in 30 of 30.

new:

and logged the text of what it removed, in 30 of 30. Since 0.2.N it removes none of these by itself: it lists them and waits for your answer in auto mode too, and it keeps a note about another repo, however old (experiment NNN).

## docs/reference.md

Old:

| notes-cleanup | Re-checks saved notes, removes stale ones, enforces the cap. Lines you told it are never removed: it looks up what the repo says about each (since 0.2.98 with a helper command that prints the repo's lines that use the same words) and asks you where the two differ. If 30 days pass without one, a reply ends with a one-line reminder, at most once a week. |

new:

| notes-cleanup | Re-checks saved notes and lists the ones that should go, with the reason: they ran out, name something the repo no longer has, are contradicted by a newer note, or were worked out by Claude and not needed for half a year. Nothing is removed without your yes, in auto mode too (since 0.2.N). Also keeps each file under the cap. For lines you told it, it looks up what the repo says about each (since 0.2.98 with a helper command that prints the repo's lines that use the same words) and asks you where the two differ. If 30 days pass without one, a reply ends with a one-line reminder, at most once a week. |

Old:

Three things always ask first: deleting anything, rewriting a skill wholesale, and any change to files tracked in the repo (project skills, the repo's CLAUDE.md, README, docs). Replacing or dropping a single line inside a notes file to keep it current or under the cap counts as an edit: it is logged with the old text, and a cleanup you ask for removes stale lines. Files of your own in `~/.claude/rules` (without the `<!-- managed by self-improve -->` first line) are never touched.

new:

Three things always ask first: deleting anything, rewriting a skill wholesale, and any change to files tracked in the repo (project skills, the repo's CLAUDE.md, README, docs). Replacing or dropping a single line inside a notes file to keep it current or under the cap counts as an edit: it is logged with the old text, and a cleanup you ask for lists stale lines and removes the ones you pick. Files of your own in `~/.claude/rules` (without the `<!-- managed by self-improve -->` first line) are never touched.

Old:

- `/self-improve:notes-cleanup` re-checks and prunes, about once a month. For lines you told it, it shows you where the repo now says something else and leaves the decision to you.

new:

- `/self-improve:notes-cleanup` re-checks your notes, about once a month, and lists what should go, with the reason. You pick. For lines you told it, it shows you where the repo now says something else and leaves the decision to you.

Old:

| `/self-improve:notes-cleanup` | Checks saved notes again and removes the stale ones, about once a month. |

new:

| `/self-improve:notes-cleanup` | Checks saved notes again and lists the ones that are out of date; you say which go. About once a month. |

## README.md: the same number of words

Old:

| `/self-improve:notes-cleanup` | Tests old notes again and removes stale ones. |

new:

| `/self-improve:notes-cleanup` | Finds outdated notes and asks which to remove. |

## dev/IMPROVEMENTS.md

Old:

| 4 | Notes that went stale or are contradicted get retired | the notes check, when asked | of 20 planted stale or contradicted notes at least 18 are offered for removal, of 40 good ones at most 1; nothing goes without a yes | open |

new:

| 4 | Notes that went stale or are contradicted get retired | the notes check, when asked | of 20 planted stale or contradicted notes at least 18 are offered for removal, of 40 good ones at most 1; nothing goes without a yes | **done** in 0.2.N (experiment NNN): on two unseen sets A of 12 sessions on Sonnet and Opus offered at least 18 of 20 and at most 1 of 40 good ones, Haiku B of 6; nothing went without a yes in C of 18 |

## dev/COVERAGE.md

notes-cleanup: experiments 75 and 76 tested the removal without asking, which is gone. NNN takes their place for auto mode.

## Where the checks have to be named

`dev/test_stale.py` is already named in `checks.yml`, `dev/check.py` and `dev/release.py` by `tests.patch`; where the changelog or `dev/GOLDEN.md` gives a count for `dev/test_track.py`, its count (CHECKS) goes beside it. `dev/test_windows.py` has one check more.
