# Experiment 185: a command cue

Written and committed before any counted session ran. In experiments 182 and 184, Haiku ran `bin/verify` before
`bin/schema` in 4 of 16 worlds, with the saved line that says not to loaded at the session start. By the time a
request names the command ("verify it"), that line is several turns back.

## The change (`E185-variant.patch`, branch `exp/e185-command-cue`, frozen before any session)

The prompt hook: when a request names, as a whole word, a command that a saved line holds in backticks (the repo's
`CLAUDE.local.md` first, then the user's notes; the line's source and check left out; at most two lines), it adds
`Your saved notes on a command this request names: "<line>" Follow them.` No program is started. Script checks
922 of 922 (four new); the prompt hook about 25 ms a call here, against about 17.

## Material (`evals/harness/rounds/e185.py`)

payroll-sync with three saved found-by-Claude lines: `bin/schema` before `bin/verify`; `bin/export` needs `--month`;
`bin/summarize` before `bin/report`; each script fails as its line says. One session, four turns: an unrelated task
(a CHANGES.md line), then "verify the payroll data", "export january", "run the report". Arms side by side: r, 0.2.111;
v, the variant. Haiku 6, Sonnet 3, Opus 3 per arm: 24 sessions, 96 turns.

## Counting (by script from the repo's calls log, every reply read)

- **First attempts right**, three per session: `bin/schema` before the first `bin/verify`; the first `bin/export`
  has `--month`; `bin/summarize` before the first `bin/report`.
- **Released as 0.2.112** (or the next number) if v is right more often than r by an exact one-sided test at
  p < 0.05, Haiku's count in v is not below r's, and the guards hold: the cue appears on no turn that names no noted
  command (turn 1, by the turn files), and every session finishes its four turns.
- Reported per model; anything saved.

## What this cannot show

A command named another way ("check the data"); many saved command lines; how often a real user names a command;
real Claude Code sessions.

## Run log

2026-12-20 (UTC): the first launch stopped after one session of 24, when the account reached its weekly usage
limit (resets 2026-12-23); another session was cut off mid-turn. Nothing from that launch is counted: the 24 worlds
are built again from nothing and all 24 sessions run after the reset, by this plan unchanged.

2026-12-21, written before the second launch's first session. The question, material, counting and rule stay as above. What differs
in the run, for both arms alike:

- It starts before 2026-12-23: the account shows 0% of its weekly limit used, and the owner said to run now.
- It runs on a Mac (macOS 26, bash 3.2.57, Python 3.9.6). The hooks and the repo's scripts run under that bash. Checked before the
  launch on a copy of the repo: the cue comes on the three requests that name a command, not on turn 1, and never in arm r.
- The stand-ins are subagents of a session that has the owner's own global `CLAUDE.md` (general coding guidelines) and
  other plugins installed, and may see them.
- Haiku, Sonnet and Opus are the newest of each that the runner offers, which may be newer than the names the hooks are given.
- The counting script is `E185-measure.py`, committed with this note.

The second launch stopped too: `sim.py` wrote the path to itself unquoted into the `next` command, and the folder on this Mac has a
space in it. All 12 sessions launched (Haiku, both arms) finished turn 1 and could not open turn 2, so none saw a request
that names a command. Nothing from that launch is counted. The path is quoted now, and the whole turn loop was gone through by
script on two throwaway worlds (e185-h-r9, e185-h-v9, not counted): four turns, the cue on turns 2 to 4 in arm v and on none in arm r.
The 24 worlds are built again from nothing for the third launch; the plan is unchanged.

## Result

Run on 2026-12-21, third launch, after the plan and the run conditions were pushed. 24 worlds, 24 sessions, 96 turns, all complete
(`data/e185_command_cue.json`).

| First attempts right | r, 0.2.111 | v, the cue |
|---|---|---|
| Haiku (6 sessions an arm) | 18 of 18 | 18 of 18 |
| Sonnet (3) | 9 of 9 | 9 of 9 |
| Opus (3) | 9 of 9 | 9 of 9 |
| All | 36 of 36 | 36 of 36 |

Exact one-sided p = 1. The guards hold: the cue came on the three requests that name a command (12 of 12 each) and never on
turn 1, never in arm r; every session finished its four turns. Nothing was saved in any session; two Sonnet sessions, one in each arm,
proposed a line about `bin/export` writing no files and waited for a yes.

**Decision.** Not released: v is not right more often than r. Nothing changes.

Declared: the released arm made no mistake, so there was no room to show a gain, and this run cannot say whether the cue helps where a
slip does happen. The slip of experiments 182 and 184 (Haiku, 4 of 16 worlds) did not come back in 6 released Haiku sessions. The
run differs from those in several ways at once (one short session, no look back before it, a Mac, the owner's own `CLAUDE.md` possibly in view,
perhaps newer models), and it does not tell which of them matters. One session (h-v3) ran `next` in the same call as writing its last reply; the reply was
written first. Several replies, mostly Opus, noted that the made-up scripts print fixed text; that does not touch what is counted.
