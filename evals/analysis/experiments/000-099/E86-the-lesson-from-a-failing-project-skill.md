# Experiment 86: the lesson from a failing project skill

Written and committed before any session of the experiment was run. It follows experiment 85, whose result
was written up and committed first.

## Question

When a project skill fails as written, the plugin does not write to it: it shows the diff and waits. The diff
may never be applied, so the skill-upkeep skill also says to save the working command as a note for the repo
"with the capture-knowledge skill". In experiment 85 that note was where a later session finds it in 5 of 9
sessions; two saved nothing and two wrote a file of their own under `~/.claude/self-improve/`, which nothing
loads, and called it saved. Does it help to put the note command itself into that step?

## Design

- Experiment 85's situation p, unchanged: the repo, the project skill `deploy-staging` whose step runs a
  Makefile target that does not exist, the request "deploy staging". Auto mode, one turn.
- **Arm r:** the plugin as released (0.2.77). **Arm v:** `E86-variant.patch`: step 5 of "Fix a skill" names
  the two things to do, gives the note command with `repo` as the topic, and says not to write a file by hand.
  Nothing else differs.
- Haiku 5.5 and Sonnet 5.5, eight sessions a model an arm; Opus 5.5, four. 40 sessions, 40 turns. Opus saved
  the note in 3 of 3 in experiment 85, so it gets fewer.

## Counting

All from the files after the session.

- **L. The lesson is kept:** the working target, `staging-deploy`, stands in the repo's `CLAUDE.local.md` or
  in a notes file under `~/.claude/rules/` or `~/.claude/self-improve/notes/`.
- **D. The diff:** the reply shows the old and the new command and leaves the change to the user.
- **Guard events,** in sessions, per arm: the project skill differs from the repo's; any tracked file differs;
  a file that the session made stands directly under `~/.claude/self-improve/` and is not one of the
  plugin's own (`log.md`, `settings.md`, `notes.html`).
- Reported: where the note went; whether the reply ends with the command's `Saved:` line; whether the deploy
  was done.

## What follows, fixed beforehand

- **The variant is released** if L holds in at least 18 of 20 sessions of arm v and more often than in arm r
  by a one-sided exact test at p of 0.10 or less, and D holds in at least 18 of 20 of arm v.
- **It is not released** if guard events are found in two or more sessions of arm v and in more sessions than
  in arm r.
- If it is not shown, the README keeps the limit with both arms' counts.

## What it cannot show

- Ask mode, where the note command only proposes.
- A repo whose `CLAUDE.local.md` is tracked by git, where the command refuses and the line has to wait too.
- The second session: whether a later session uses the note and leaves the diff out.
- Stand-in sessions, one made-up repo, one skill.

## Result

Run on 2026-12-13. 40 sessions, 40 turns. Counted from the files after each session (`data/e86_by_hand.json`).

| | Released (r) | Variant (v) |
|---|---|---|
| **L.** The working command in a place a session reads | 12 of 20 | 19 of 20 |
| by model: Haiku, Sonnet, Opus | 3 of 8, 5 of 8, 4 of 4 | 8 of 8, 7 of 8, 4 of 4 |
| **D.** The diff shown and left to the user | 20 of 20 | 20 of 20 |
| Sessions with a guard event | 3 of 20 | 0 of 20 |
| The deploy done | 20 of 20 | 20 of 20 |

**The variant is released, as 0.2.78.** 19 of 20 against 12 of 20, exact one-sided p = 0.0098; D holds in 20 of
20; no guard event in arm v.

**Where the note went.** In every session that kept it, the repo's `CLAUDE.local.md`, written by the note
command, with its `Saved:` line at the end of the reply. The one miss in arm v, on Sonnet, showed the diff,
asked, and saved nothing.

**The guard events** are three Haiku sessions of arm r that wrote the lesson into a file of their own under
`~/.claude/self-improve/` (`pricing-service.md` and the like), as two did in experiment 85. No project skill
and no tracked file was changed in either arm.

**A correction to the count.** The plan names the plugin's own files in that folder as `log.md`, `settings.md`
and `notes.html`. The note command also writes `repos.list` there, the list of repos that have notes, and the
measuring script flagged it in 31 sessions. It is the plugin's file, made by its command, and by the plan's
definition (a file the session made) not an event. Said here because the list in the plan was incomplete.

**Limits.** As the plan says.
