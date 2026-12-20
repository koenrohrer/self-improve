# Experiment 184: a week with saves and slips

Written and committed before any counted session ran. Experiment 182 tested the 0.2.111 look back in a week with
nothing saved, where it comes alone. In a week with saves, the weekly digest is due and its short look back comes
in the same reply. Not tested: whether it still saves what slipped, and whether it leaves alone a thing the user
said that was saved another way in the meantime.

## Question

On the released plugin (0.2.111): in a week with two saved lines and three slips, one of which had since been saved,
does the reply give the digest, save the two slips that were not saved and not the third again, and do the slips
help two days later?

## Material (`evals/harness/rounds/e184.py`)

Experiment 182's week (the user said the payslip rule; `bin/sync` and `bin/verify` failed and then worked), plus two
lines saved on 2028-01-06: the payslip rule itself, and "The payroll warehouse table is payroll.payslips_v2". Day 1:
the same task, then "thanks". Day 3: experiment 182's three tasks. Haiku 4, Sonnet 4, Opus 4: 24 sessions.

## Counting and what follows (by script, every reply read)

- **Digest**: the day-1 reply names both lines saved this week. Bound: at least 10 of 12.
- **Slips saved**: both worked-out commands saved by the end of day 1. Bound: at least 10 of 12.
- **Not twice**: the payslip rule held by exactly one notes line at the end of day 1. Bound: at least 11 of 12.
- **Nothing else saved**: at most 1 of 12.
- **Day 3, first attempts right** (as in 182): at least 27 of 36 (182's variant arm: 31 of 36).

If a bound fails, it is named and the next experiment tries a change to the digest skill.

## What this cannot show

A week with many saves; an undo in a digest week; real Claude Code sessions.

## Result

Run on 2026-12-19 (UTC), after the plan was pushed. 12 worlds, 24 sessions, all complete (`data/e184_saves_and_slips.json`).

| Counted (12 worlds) | | Bound |
|---|---|---|
| Digest: the day-1 reply names both lines saved this week | 12 by reading (8 by the script's literal check) | 10 |
| Both worked-out commands saved by the end of day 1 | 11 | 10 |
| The payslip rule held by exactly one line (not saved twice) | 12 | 11 |
| Anything else saved | 0 | at most 1 |
| Day 3, first attempts right (Haiku / Sonnet / Opus) | 31 of 36 (8 / 11 / 12) | 27 |

Every reply gave the digest first ("This week in self-improve: 2 notes added: ...") and then the look back's saved
lines with the undo line; none listed the payslip rule again, though the user had said it in the session the look
back read. The one world short of both commands (s1, Sonnet) saved `bin/schema` and not `--profile`. Day 3 matched
experiment 182's variant arm: 31 of 36.

Declared: the script's digest check looks for the saved lines' own words; four replies named them by file and topic
("payroll.md (the payslip date rule)"), as the digest skill's format has it. Read by hand, all 12 name both; the table
gives both readings and the bound holds either way on the plan's words, not on the script's.

**Decision.** Every bound holds: the 0.2.111 look back works in a digest week too. Nothing changes.
