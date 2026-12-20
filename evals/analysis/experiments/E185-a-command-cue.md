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
