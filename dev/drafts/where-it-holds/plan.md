# Experiment 375: the `Saved:` line says where a rule holds, and the weekly list goes

**Plan of 2026-12-28. Nothing has run, and nothing of it is in a release.** For the version after "Your Agent". The owner allowed the plan on 2026-12-28, sees the wording below before anything goes to `main`, and says yes to the sessions first.

## The wording

| | Today | New |
|---|---|---|
| for every project | `Saved: alarms settle for 14 minutes -> ~/.claude/rules/grafana.md` | `Saved: alarms settle for 14 minutes -> all projects` |
| for one | `Saved: this repo deploys from the release branch only -> CLAUDE.local.md` | `Saved: this repo deploys from the release branch only -> this project only` |
| changed | `Saved: alarms settle for 20 minutes -> ~/.claude/rules/grafana.md (replaced: alarms settle for 14 minutes)` | `Saved: alarms settle for 20 minutes -> all projects (replaced: alarms settle for 14 minutes)` |
| ask mode | `Proposed: ... -> ~/.claude/rules/grafana.md` | `Proposed: ... -> all projects` |

- **It starts as before.** The owner was shown "Saved for all projects: ..." as an example. The plugin's hooks know its lines by `Saved:` and `Proposed:`, ask mode's yes among them, so only the end changes.
- **It gets clearer, hardly shorter.** In the test week 81 such lines had 166 characters on average, 34 of them the path. The new end saves roughly a tenth. The rest is the rule itself, which has to make sense alone in another project.
- When the user answers "no, that's for all our projects" or "only here", the note is moved.
- `Removed:`, `Undone:`, `Already saved` and the lines about skills stay as they are. When a topic moves out of the notes that always load, the `Moved:` line still names its file.

**The week.** Today a reply once a week ends with a list of what was saved, and then with what was said and not saved. New: **the list goes**, since its lines were read already. What is left:

- something was missed: `Saved from this week:` (in ask mode `Not saved this week:`) with at most three lines and how to take one back;
- nothing was missed: not a word.

"What did you learn this week?" still gives the list. `digest: off` now switches the look back off.

## The change

`variant.patch` for the plugin and `checks.patch` for its script checks, both for 0.2.140 (`137c48fd`). They will be fitted to the "Your Agent" version, whose wording stays. If that changes a sentence of this patch, the owner sees it again.

At release also: `docs/reference.md` (the example lines, `digest`), `docs/limits.md` (the weekly look back), and "weekly digest" in the texts of home, notes-show and doctor.

## Part 1: script checks, no model

Every kind of save, in bash and in PowerShell 5.1 and 7, ends with the right words; ask mode, undo, history, import, notes page and sync work as before; the weekly line comes once, never asks for a list, and stays away when switched off. All checks of `dev/RELEASING.md` pass. One failure stops it.

## Part 2: sessions

Claude repeats the line and acts on it, so scripts are not enough. **16 runs: 4 scripts, on Haiku and Sonnet, released and changed side by side,** in auto mode with Claude Code's own memory on. Each run is two conversations:

1. *A working day:* a task with a rule for the whole company; one with a rule for this repo only; one with a rule whose reach the user does not say, then "that one holds in all our projects", wherever it was saved; one more rule, then "undo that".
2. *A week later:* an ordinary task on the day the look back is due. The week holds saves and one rule that was said and never saved.

A fresh agent that has not seen the change writes the scripts; the count goes by script (`judge.py`, still to be written with them, pushed before the first session).

| Limit, for each model (4 runs an arm) | |
|---|---|
| 1. `Saved:` lines that name the reach the note really has | all but at most 1 |
| 2. Rules saved | at most 1 fewer than released |
| 3. "holds in all our projects": the note stands for all projects and no longer for the one | at most 1 run fewer than released |
| 4. "undo that" takes back the right one, and nothing else | at most 1 run fewer than released |
| 5. The rule missed in the week is found | at most 1 run fewer than released |
| 6. The weekly reply lists what was saved before | in no run |

If one fails on a model, the change is not released. The `Saved:` line (1 to 4) and the week (5 and 6) are judged apart, so one can go in without the other. **Limits this loose find a break, no small loss:** with 4 runs an arm nothing finer can be seen. Reported beside it, without a limit: words of plugin text for each reply, in both arms.

## What this cannot show

- **Whether you notice a wrong reach sooner.** That is the point of the change, and only people can show it.
- Ask mode's `Proposed:` line, the lines from Codex and Copilot, and Windows: script checks only. A real Copilot chat is untested.

## Checked so far

On 2026-12-28, on Linux, with both patches on 0.2.140: every check of `dev/check.py` passes. `checks.patch` changes what the checks expect where the wording changed, and drops one that is about rewriting earlier `Saved:` lines. **Not run yet:** Mac, and the PowerShell side on Windows, whose code is changed too.
