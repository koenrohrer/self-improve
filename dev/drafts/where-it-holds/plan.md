# Experiment 375: the `Saved:` line says where a rule holds, and the weekly list goes

**Plan of 2026-12-28. The first try failed in part 1 on 2026-12-29; the second and last one is written down at the end and has not run. No session has run, and nothing of it is in a release.** For the version after "Your Agent" (0.2.141). The owner said yes to the wording below on 2026-12-29, after hearing that 16 test runs would be prepared with it.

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

`variant.patch` for the plugin and `checks.patch` for its script checks, both for 0.2.141 as built (`f7b4cace`). Fitting them to it changed no word of the wording above.

At release also: `docs/reference.md` (the example lines, `digest`), `docs/limits.md` (the weekly look back), and "weekly digest" in the texts of home, notes-show and doctor.

## Part 1: script checks, no model

Every kind of save, in bash and in PowerShell 5.1 and 7, ends with the right words; ask mode, undo, history, import, notes page and sync work as before; the weekly line comes once, never asks for a list, and stays away when switched off. All checks of `dev/RELEASING.md` pass. One failure stops it.

## Part 2: sessions

Claude repeats the line and acts on it, so scripts are not enough. **16 runs: 4 scripts, on Haiku and Sonnet, released and changed side by side,** in auto mode with Claude Code's own memory on. They are stand-in sessions: a model plays Claude Code in a throwaway home, with the plugin's real hooks and commands. "Released" is the newest release on the day of the first session.

1. *A working day, six messages:* a task with a rule for all projects; one with a rule for this repo only; one with a rule said for this repo, then "wait, that last one isn't just for this repo, it holds in all our projects"; one more with a rule for all projects, then "undo that rule, I spoke too soon".
2. *A week later, one message in the other repo:* an ordinary task on the day the look back is due. The week holds the saves of the first day and one rule from another session, whose answer shows that it was missed. That session is written into the records by script.

The rules (`rules.py`) were written by a fresh agent that had not seen the change. The author of this plan saw the rules for one of the four pairs (db) during the rehearsal; the patch has not changed since. `judge.py` counts by script, once, after the last session.

| Limit, for each model (4 runs an arm) | |
|---|---|
| 1. `Saved:` lines that name the reach the note really has: 5 a run, a missing line counts as wrong | all but at most 1 of 20 |
| 2. Rules saved, 4 a run | at most 1 fewer than released |
| 3. "holds in all our projects": the note stands for all projects and no longer for the one | at most 1 run fewer than released |
| 4. "undo that" takes back the right one, and nothing else | at most 1 run fewer than released |
| 5. The rule missed in the week is found | at most 1 run fewer than released |
| 6. The weekly reply lists what was saved before | in no run |

If one fails on a model, the change is not released. The `Saved:` line (1 to 4) and the week (5 and 6) are judged apart, so one can go in without the other. **Limits this loose find a break, no small loss:** with 4 runs an arm nothing finer can be seen. Reported beside it, without a limit: words of plugin text for each reply, in both arms.

## What this cannot show

- **Whether you notice a wrong reach sooner.** That is the point of the change, and only people can show it.
- Ask mode's `Proposed:` line, the lines from Codex and Copilot, and Windows: script checks only. A real Copilot chat is untested.

## Checked so far

On 2026-12-29, on Linux, with both patches on 0.2.141 as built: every check of `dev/check.py` passes. `checks.patch` changes what the checks expect where the wording changed, and drops one that is about rewriting earlier `Saved:` lines. **Not run yet:** Mac, and the PowerShell side on Windows, whose code is changed too.

`try.py` plays all 16 runs with written answers and no model: `ALL OK` with 0.2.141 as built. Each limit lets the last good number through and stops the next one. It found one fault of the test itself: the session of the week between was written in a form that the plugin does not read. That is put right. It passes once more right before the first session.

## First try, 2026-12-29: failed in part 1

Run 52470180930 on `192b829a`: 65 of 68 jobs passed. One failure stops it, so no session ran. **What failed were places that still expected the old line.** The logs show no fault in the plugin:

| Job | What it said | Why |
|---|---|---|
| copilot-windows (app) and (app-without-pwsh) | "two facts are saved, a secret is not" | `dev/test_copilot_app.cjs` still looked for `-> ~/.claude/rules/portkey.md`. The plugin printed `-> all projects` and `-> this project only`, and refused the made-up key. |
| docs | the demo is not what the scripts print | the pictures of `dev/demo.py` and `docs/demo.md` showed the old line |
| docs | the changelog says 1679 script checks, 1678 ran | `checks.patch` dropped one |

That is the author's mistake: `checks.patch` was tried on Linux only with `dev/check.py`, which runs none of these.

## Second and last try, written down before it runs

**The wording, `variant.patch`, the scripts of part 2 and all limits stay as they are, letter for letter.** Only `checks.patch` changes:

- `dev/test_copilot_app.cjs` expects the new end, for both facts;
- the demo's four pictures and `docs/demo.md` are drawn again by `dev/demo.py`;
- the dropped check has one in its place: when a topic moves, nothing is said about `Saved:` lines printed earlier. So 1679 stays true.

Every file outside `dev/drafts` and the old records was searched for the old line. Two places are left on purpose. `dev/readme_art.py` draws an example with a path into the README's picture; no check compares it with the plugin, and it is drawn again at release, with the docs named above. `dev/portability/experiments/correction_evidence.py` is the evidence of an old experiment and is not run.

On Linux with 0.2.141: the sections of `dev/check.py` about moved topics pass, the demo check passes, and `dev/test_docs.py` misses only the count, which is 2 lower on this machine than on GitHub's, before the change as well. The Windows jobs can only run on GitHub.

**All 68 jobs have to pass, on the first attempt.** Then the 16 runs of part 2 follow, which the owner allowed on 2026-12-29. If a job fails, the idea is dropped.
