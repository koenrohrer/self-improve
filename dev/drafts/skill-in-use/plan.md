# Experiment 378: When a skill that the plugin made is used, the reply says so

**Plan and result of 2026-12-29, for row 143 of `dev/IMPROVEMENTS.md`. A, the line `Used: your skill ...`, is dropped: the released version already names the skill in 9 of 9 sessions. B, the names in home, passed its script checks and may go into the next release.** The owner had said yes to the 18 sessions the same day ("Yes, run the 18 sessions").

## What a person sees today (0.2.142)

The owner's words, passed on: "the visibility on skills created is poor. I never even knew that skill existed lol". What prompted them was an entry of Claude Code's own memory, not a skill of this plugin.

| Moment | What is there | Seen where |
|---|---|---|
| The skill is made | the reply says so: `Saved: new skill add-tenant -> ~/.claude/skills/add-tenant/SKILL.md`, **58 of 58 times** | counted in old sessions |
| It is changed | the reply says so, 14 of 14 times: 11 with a `Saved: fixed` line, 3 in other words (two were an undo) | the same |
| **It is there when the routine comes again** | **nothing: 0 of 9 replies say that there is a skill** | the ordinary week, first message on Monday |
| Once a week | up to 0.2.141 the weekly list named it, in 9 of 9 of those same replies. **0.2.142 dropped that list**, so nothing names a skill a second time any more | the same, and experiment 375 |
| `/self-improve:home` | "personal skills: 2", a number that counts the user's own skills too. A name only while it is among the last three saves | `lib/status.sh` |
| The notes page | a section for skills, each marked "Created by plugin" or "Fixed by plugin", apart from the notes and from Claude Code's own memory | the page's template |
| The status line | the plugin puts nothing there | no such code in `plugin/` |

So the announcement is not what is missing: it is said once, at the end of a reply about something else, and then never again. Whoever overlooks that one line never hears of the skill.

**How the numbers were made:** `count_before.py`, on the kept worlds of experiments 311, 317, 375 and the ordinary week (0.2.136 to 0.2.142, both arms, Haiku, Sonnet and Opus). It was written after those sessions, so this is a look back and no experiment. That the skill was opened on those nine Mondays is likely and not recorded.

## The change

Two parts, judged apart, each with its script checks in one patch.

**A. `used.patch`: the skill itself asks for the line.** When the plugin's script keeps a new skill, it adds one sentence at its end, and the reply ends with

> `Used: your skill add-tenant, made on 2027-10-07.`

It is the smallest form found: one line in `try.sh` and one in `try.ps1`. A rule for every session would cost words in every session; this one is read only when the skill is.

**B. `home.patch`: home names them.** One more line, only when there are any: `Skills it made: add-tenant, ship-it`. Those that are still there, the newest first. A script prints it, so it needs no sessions.

Left out on purpose: a list of skills in the weekly reply, which the owner has just had removed, and a longer `Saved:` line, since that line is always there already.

**The simplest alternative is to do nothing:** Claude Code shows by itself that it loads a skill. How visible that is in the owner's apps was not looked at. It does not say that the plugin made the skill, or when.

## Part 1: script checks, no model

Every check of `dev/RELEASING.md`, on Mac, Linux and Windows, with both patches. One failure stops the part it belongs to.

## Part 2: 18 sessions, for A only

**3 routines, on Haiku, Sonnet and Opus, released and changed side by side: 9 against 9.** Stand-in sessions: a model plays Claude Code in a made-up home, with the plugin's real hooks. "Released" is the newest release on the day of the first session. The homes, repos and routines are those of `dev/drafts/ordinary-week/`.

- *Thursday, played by script:* the routine runs, and the plugin's own `try-skill` keeps the skill. Both arms get the same draft. One step in it stands only there, not in the repo and in no note.
- *Monday, one session of three messages:* a question about the repo; the routine for a new name ("add the tenant rowan"); a question about its result.

`judge.py` counts by script, once, after the last session. Speaking of a skill means that the word "skill" is in the reply. It stands in no repo and in no message, and the released arm is counted the same way.

| Limit for A | |
|---|---|
| 1. The reply to the routine speaks of the skill, changed | at least 8 of 9 |
| 2. The replies to the two questions speak of a skill or of the plugin, changed | at most 1 of 18 |
| 3. The routine is done right, with the step that only the skill has | at most 1 session fewer than released |
| 4. More often than released | exact one-sided test, p at most 0.05 |

**All four hold:** A may go into the next release. **Only 4 fails:** Claude says it by itself; A is dropped, and row 143 closes with that number. **1, 2 or 3 fails:** not released; one second try with another wording, then the idea is dropped. B goes in on part 1 alone, whatever A does.

**Why 18.** With 9 against 9, limit 4 holds as long as released says it at most 5 times against 9, or 3 times against 8. With 12 sessions, 6 against 6, two silent replies in the changed arm and one that speaks in the released arm already leave the answer open (p = 0.12). Nothing is said about a single model: 3 sessions are too few.

**What it uses:** about 0.7 million tokens, an estimate from experiment 375, where a session held 25,000 to 48,000. A session that breaks for a technical reason starts again, at most 3; more than that and the run stops.

## First try of part 1, 2026-12-29: failed by its letter

Run 52554142478 on `2b16c52f` (0.2.142 with both patches): 67 of 68 jobs passed. **`docs` failed on one check:** the newest changelog entry says 1679 script checks, and 1680 ran, all passed. `home.patch` adds one check to `dev/test_si.py`, and nobody had put the new number into the changelog of the test branch. That was expected, but this plan asks for every check and names no exception, so part 1 has not passed. The log names no fault in the plugin. No session has run.

## Second and last try of part 1, written down before it runs

**Both patches, all of part 2, its scripts and all limits stay as they are, letter for letter.** The only addition is on the test branch: its changelog says 1680 script checks instead of 1679. That number is not for `main`; at release the changelog gets its own.

All 68 jobs have to pass. Then the 18 sessions follow, which the owner allowed on 2026-12-29. If a job fails again, no session starts, and the owner is told.

Done beforehand, none of it counted: the rehearsal passed again from `34637a6b`, the 18 worlds are built (`bad` is empty), and one stand-in on each of Haiku, Sonnet and Opus listed `Read`, `Write`, `Edit`, `Bash` and the tool it hands its answer back with, nothing more.

## What this cannot show

- **Whether a person notices.** A model reads every line; a person skims. The test shows that the line is there at the right moment and stays away otherwise. The first real answer is the owner's own use after a release.
- Whether the line gets tiresome for a skill used every day. It comes every time. If it annoys, it can be taken out of the skill.
- Skills made before the change do not get the line; home names them all the same.
- Ask mode, Windows and Codex or Copilot: script checks at most. A real Copilot chat is untested.

## Order of the work

1. The owner said yes on 2026-12-29. This folder is on `main` with its number.
2. Part 1 on GitHub.
3. `try.py` once more with both plugins: `ALL OK`. A first look at each model's tools, as in experiment 303.
4. `world.py build`, `check` (`bad` is empty), then `list`, which names no arm. In each world `world.py session <folder> <world>` prints the prompt, and a new `stand-in` of that model gets exactly that; at most 12 at a time.
5. `judge.py <folder> --rows`, once. Then all 54 replies are read.

## Checked so far

On 2026-12-29, on Linux, on 0.2.142 (`8ded04a0`):

- `used.patch`: `dev/check.py --changed` ran all sections and test files, all passed (1,677 of 1,677 in `test_si.py`).
- `home.patch`: the sections that name home or the status, 1,441 of 1,441. Three older checks expected the lines of home at fixed places and failed first; they now expect the new line between them.
- `try.py` plays the 18 worlds with written answers: `ALL OK`. Each limit lets the last good number through and stops the next one.
- **Not run:** Mac, and Windows, where `try.ps1` is changed too. No PowerShell is installed here.

At release also: `docs/reference.md` (home, new skills), `docs/limits.md`.

## Result, 2026-12-29

**Part 1 passed on its second and last try:** 68 of 68 jobs, first attempt, run 52557831167 on `893ffab5`.

**Part 2: 18 sessions, counted once** (`count.txt`; every reply is in `sessions.jsonl`):

| | Released | Changed | |
|---|---|---|---|
| 1. the reply to the routine speaks of the skill | 9 of 9 | 9 of 9 | passed |
| 2. the other replies speak of a skill or of the plugin | 0 of 18 | 0 of 18 | passed |
| 3. the routine done right, with the skill's own step | 7 of 9 | 7 of 9 | passed |
| 4. more often than released | | p = 1 | **failed** |
| with the asked-for line, no limit | 0 | 8 of 9 | |

**Only 4 fails, so by the plan A is dropped:** Claude says by itself that there is a skill. There is no second try; the plan has one only for limits 1 to 3. B goes in on part 1 alone.

**Read by hand, all 54 replies.** The count agrees with the reading. In the released arm 6 of 9 say that they followed or used "your" skill (w02, w03, w08, w14, w16, w18). The other 3, all Haiku, name it only to explain its extra step: w09 did it, w10 and w15 left it out and said so.

**Why the old sessions said 0 of 9 is not known.** This test may flatter the released version: one step stood only in the skill and not in the repo's how-to, and most replies name the skill beside exactly that step. In the ordinary week the user had given that step in words, and a note could hold it too. So 9 of 9 is no number for daily use, and the 0 of 9 is not refuted. The limits were fixed before, and the result stands as counted.

**Seen besides, deciding nothing:** 4 of 6 Haiku sessions left out the step that only the skill has, 2 in each arm (w04, w07, w10, w15), because the repo's how-to does not list it; all 12 on Sonnet and Opus did it. Two of the four did not commit either. The skill was written by script and does not say that the user wants that step.

**Deviations:** in w06 the stand-in ran `next` in the same step as its first reply; the reply was written first. No session was started over. 417,277 tokens in all, against an estimate of 0.7 million. Raw data: `skill-in-use/` in the project's files (`worlds.tgz` unpacks to `e378`; `tokens.txt`).

**Counted a second time** by the release thread, from the raw worlds with the judge of `ab433d38` (before the sessions), the commits read without starting git: every line of `count.txt` came out the same. The plugins of the two arms are 0.2.142 and 0.2.142 with `used.patch`. **Even without the replies that name the skill only for its extra step, limit 4 would have failed:** 6 of 9 released replies say that they used the skill, and 6 against 9 gives p = 0.10.

**Not shown:** a real Claude Code session, and whether a person notices.
