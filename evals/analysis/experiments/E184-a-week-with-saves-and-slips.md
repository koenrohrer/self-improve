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
